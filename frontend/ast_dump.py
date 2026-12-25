#!/usr/bin/env python3
"""
frontend/ast_dump.py
--------------------
Parses a Python source file into an enriched AST and outputs JSON
for the py2v V-side transpiler.

Enrichments beyond standard ast.parse():
  - node_type field on every node (named to avoid V json2's `_type`
    sumtype discriminator, which would make decode[json2.Any] fail)
  - mutable_vars, is_void, is_generator on FunctionDef
  - is_class_method, class_name on methods
  - is_mutable on Name nodes
  - redefined_targets on Assign nodes
  - level (nesting depth) on For/While/If
  - docstring_comment on Module
  - __main__ guard rewritten to main() function
  - condition_walrus_names and lower_condition_walrus for enclosing-scope lowering

Usage:
    python frontend/ast_dump.py <source.py>
"""

import __future__
import ast
import collections
import copy
import functools
import importlib.util
import json
import keyword
import operator
import re
import sys
import os
import unicodedata
from dataclasses import dataclass, field
from string import Formatter
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple, Union

import comprehension_targets
import infer
import itertools_calls
import symbols
import list_refs
import string_sites
import static_string_values
import string_list_display


@dataclass
class AnalysisContext:
    """Per-file analysis results threaded through _node_to_dict.

    Replaces module-level mutable globals to prevent inter-file state
    pollution when processing multiple files in the same interpreter session.
    """
    var_annotations: Dict[str, str] = field(default_factory=dict)
    func_ret_annotations: Dict[str, str] = field(default_factory=dict)
    slots_by_class: Dict[str, ast.expr] = field(default_factory=dict)
    field_types: Dict[str, str] = field(default_factory=dict)
    class_field_types: Dict[str, Dict[str, str]] = field(default_factory=dict)
    # Lexical bindings of the file (symbols.analyze), or None when it could not be resolved.
    table: Optional[symbols.SymbolTable] = None
    # Types of the file (infer.run), or None when they could not be inferred.
    facts: Optional[Any] = None

    def text_shape(self, node: ast.AST) -> str:
        """How Python shows a value V may hold as an array, by the type the file declares: "plain"
        (lists and dicts), "bytes" or "int_tuple" (either or None), else "other"; "" holds none."""
        if shape := getattr(node, "_nested_text_shape", ""):
            return shape
        type_id = getattr(node, "_represented", None)
        if self.facts is None or type_id is None:
            return ""
        types, kinds, pending = self.facts.types, [], [type_id]
        while pending:
            entry = types[pending.pop()]
            kinds.append("object" if entry.get("class_binding") is not None else entry["k"])
            pending += [entry[key] for key in ("elem", "key", "value") if key in entry]
            pending += entry.get("elems", []) + entry.get("members", []) + entry.get("args", [])
        tuples, held = kinds.count("tuple") + kinds.count("tuple_of"), set(kinds) - {"union", "none"}
        if not held & {"list", "dict", "set", "tuple", "tuple_of", "bytes", "instance"}:
            return ""
        if held <= {"list", "dict", "bool", "int", "float", "str", "object"}:
            return "plain"
        # a None other than the value itself, such as an item of the tuple, has no helper's text
        own = [types[member]["k"] for member in types[type_id].get("members", [])]
        int_tuple = tuples == 1 and held <= {"tuple", "tuple_of", "int"} and kinds.count("none") == own.count("none")
        return "bytes" if held == {"bytes"} else "int_tuple" if int_tuple else "other"

    def bool_text(self, node: ast.AST) -> str:
        """Python text for array-backed tuples and for containers of bools."""
        if getattr(node, "_empty_tuple_text", False):
            return "tuple_empty"
        if shape := getattr(node, "_tuple_result_text", ""):
            return shape
        type_id = getattr(node, "_represented", None)
        if self.facts is None or type_id is None:
            return ""
        types, kinds, pending = self.facts.types, [], [type_id]
        top = types[type_id]
        if shape := _scalar_tuple_text(types, top):
            inferred = types[getattr(node, "_type", type_id)]
            fallback = "" if isinstance(node, ast.Call) else shape
            return shape if _scalar_tuple_text(types, inferred, fallback) == shape else ""
        if top["k"] in ("tuple", "tuple_of", "set"):
            items = top["elems"] if top["k"] == "tuple" else [top["elem"]]
            if items and all(types[item]["k"] == "bool" for item in items):
                return "set" if top["k"] == "set" else "tuple"
            return ""
        while pending:
            entry = types[pending.pop()]
            kinds.append(entry["k"])
            pending += [entry[key] for key in ("elem", "key", "value") if key in entry]
        held = set(kinds)
        if kinds[0] not in ("list", "dict") or "bool" not in held or not held <= {"list", "dict", "bool", "int", "str"}:
            return ""
        return "list_str" if "str" in held else "list"

    def scalar_annotation(self, node: ast.AST) -> str:
        """The native annotation for an expression whose type is known or declared."""
        if self.facts is None:
            return ""
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        if type_id is None:
            return ""
        kind = self.facts.types[type_id]["k"]
        if kind == "list":
            # a list of str or of bool, where the element type is exact
            elem = self.facts.types[type_id].get("elem")
            inner = self.facts.types[elem]["k"] if isinstance(elem, int) else ""
            return {"str": "[]string", "bool": "[]bool"}.get(inner, "")
        if kind in ("tuple", "tuple_of"):
            shape = self.facts.types[type_id]
            members = shape["elems"] if kind == "tuple" else [shape["elem"]]
            if members and all(self.facts.types[member]["k"] == "int" for member in members):
                return "tuple[int, ...]"
        if kind == "int" and self._holds_declared_float(node):
            # `x: float` called with 1 holds an int in Python, but V declares it f64
            return ""
        return {"int": "int", "float": "float", "str": "string", "bool": "bool",
                "bytes": "bytes"}.get(kind, "")

    def set_items(self, node: ast.Call) -> str:
        """`int` or `float` for a builtin `set(x)` whose items are all known to be that one
        type. Python prints `1`, `1.0` and `True` each in its own way, so only such a set can
        be sorted as one V array."""
        if (self.facts is None or not isinstance(node.func, ast.Name) or node.func.id != "set"
                or getattr(node.func, "_binding", None) is not None
                or len(node.args) != 1 or node.keywords):
            return ""

        def items(type_id: Optional[int]) -> str:
            entry = self.facts.types[type_id] if type_id is not None else {}
            elem = entry.get("elem") if entry.get("k") == "set" else None
            return self.facts.types[elem]["k"] if isinstance(elem, int) else ""

        inferred = items(getattr(node, "_type", None))
        assumed = items(getattr(node, "_assumed", None)) or inferred
        if assumed == "int":
            return "int"
        # a float annotation also admits an int, so a float needs the evidence of every value
        return "float" if assumed == inferred == "float" else ""

    def _holds_declared_float(self, node: ast.AST) -> bool:
        for part in ast.walk(node):
            binding_id = getattr(part, "_binding", None) if isinstance(part, ast.Name) else None
            if binding_id is None or binding_id >= len(self.facts.bindings):
                continue
            declared = self.facts.bindings[binding_id].get("declared")
            if declared is not None and self.facts.types[declared]["k"] == "float":
                return True
        return False

    def native_map_annotation(self, node: ast.AnnAssign) -> Optional[str]:
        """A local map may be native only when all inferred writes keep its value type."""
        if self.table is None or self.facts is None or not isinstance(node.target, ast.Name):
            return None
        binding_id = getattr(node.target, "_binding", None)
        if binding_id is None:
            return None
        binding = self.table.bindings[binding_id]
        if (binding.is_param or len(binding.sites) != 1
                or self.table.scopes[binding.scope].kind != "function"):
            return None
        declared = self.facts.bindings[binding_id].get("declared")
        if declared is None or self.facts.types[declared]["k"] != "dict":
            return None
        value_kind = self.facts.types[self.facts.types[declared]["value"]]["k"]
        if value_kind not in ("unknown", "dynamic"):
            return None
        if not isinstance(node.value, ast.Dict) or not node.value.keys or None in node.value.keys:
            return None
        actual = getattr(node.value, "_represented", None)
        whole = self.facts.bindings[binding_id].get("inferred")
        initial = _annotation_for_type(self.facts.types, actual) if actual is not None else None
        final = _annotation_for_type(self.facts.types, whole) if whole is not None else None
        return initial if initial == final else None

    def owned_names(self, scope_node: ast.AST) -> Set[str]:
        """Names the scope that `scope_node` opens binds itself: its parameters and locals."""
        scope_id = getattr(scope_node, "_scope_id", None)
        if self.table is None or scope_id is None:
            return set()
        return {b.name for b in self.table.bindings if b.scope == scope_id}

    def int_defaults(self, fn: ast.FunctionDef) -> Dict[ast.If, str]:
        """An optional integer becomes an int at its sole assignment under a None guard."""
        if (self.table is None or self.facts is None or not isinstance(fn, ast.FunctionDef)
                or getattr(fn, "_is_nested", False) or getattr(fn, "_is_class_method", False)
                or fn.decorator_list):
            return {}
        pending = {a.arg for a in fn.args.args
                   if _annotation_to_str(a.annotation) in ("Optional[int]", "typing.Optional[int]")}
        if not pending or _is_generator(fn):
            return {}

        guards = {}
        for idx, stmt in enumerate(fn.body):
            if not pending:
                break
            # Only a first use at function scope can establish the type for the rest
            # of the body. Earlier statements still run before the default is read.
            used = {n.id for n in ast.walk(stmt) if isinstance(n, ast.Name)}
            first = pending.intersection(used)
            pending.difference_update(used)
            if not (first and isinstance(stmt, ast.If) and not stmt.orelse and len(stmt.body) == 1):
                continue
            test, assign = stmt.test, stmt.body[0]
            if not (isinstance(test, ast.Compare) and len(test.ops) == 1
                    and isinstance(test.ops[0], ast.Is) and isinstance(test.left, ast.Name)
                    and isinstance(test.comparators[0], ast.Constant) and test.comparators[0].value is None):
                continue
            name = test.left.id
            binding = self.table.binding(getattr(fn, "_scope_id", -1), name)
            if (name not in first or not binding or not binding.is_param or binding.captured
                    or len(binding.sites) != 2):
                continue
            # A later None comparison or `match n: case None:` compares against `none`,
            # which is invalid once `n` is unwrapped to `int`.
            if any(
                (isinstance(n, ast.Compare)
                 and any(isinstance(c, ast.Constant) and c.value is None for c in ast.walk(n))
                 and any(isinstance(c, ast.Name) and c.id == name for c in ast.walk(n)))
                or (isinstance(n, ast.Match)
                    and any(isinstance(c, ast.Name) and c.id == name for c in ast.walk(n.subject))
                    and any(isinstance(c, ast.MatchSingleton) and c.value is None for c in ast.walk(n)))
                for later in fn.body[idx + 1:] for n in ast.walk(later)
            ):
                continue
            # A call can supply a float despite the annotation. Keep such a value
            # out of integer storage even when the fallback itself is an int.
            info = self.facts.bindings[binding.id]
            declared = info.get("declared")
            if declared is None or info.get("assumed") != declared:
                continue
            if (isinstance(assign, ast.Assign)
                    and len(assign.targets) == 1 and isinstance(assign.targets[0], ast.Name)
                    and assign.targets[0].id == name and self.scalar_annotation(assign.value) == "int"
                    and not any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(assign.value))):
                guards[stmt] = name
        return guards

    def rebound_parameters(self, scope_node: ast.AST) -> Set[str]:
        """Parameters of the function that its body binds again (`n -= 1`, `x = lo`)."""
        scope_id = getattr(scope_node, "_scope_id", None)
        if self.table is None or scope_id is None:
            return set()
        return {b.name for b in self.table.bindings
                if b.scope == scope_id and b.is_param and b.rebound}

    def list_items(self, lists: List[ast.AST], items: Sequence[ast.AST] = ()) -> str:
        """The annotation of the items of `lists`, and of `items`, where all are lists and items of
        one exactly known item type, by the values (`_assumed`) and by the declarations
        (`_represented`) alike, else "". V then holds every part in one array type: no literal
        part takes another type from the part beside it."""
        if self.facts is None or not lists:
            return ""
        # a comprehension inside another reads both loops' names as V's `it`, computing wrongly
        loops = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
        if any(isinstance(inner, loops) and inner is not outer for node in [*lists, *items]
               for outer in ast.walk(node) if isinstance(outer, loops) for inner in ast.walk(outer)):
            return ""
        types, found = self.facts.types, set()
        for node, is_list in [(node, True) for node in lists] + [(node, False) for node in items]:
            if getattr(node, "_ref_items", False):
                node = node.value
            # a shared list's slice, a runtime call, is a list of the shared list's type
            if getattr(node, "_api", "") in ("__py2v__.list_ref_slice", "__py2v__.list_ref_slice_step"):
                node = node.args[0]
            for layer in ("_assumed", "_represented"):
                type_id = getattr(node, layer, None)
                if type_id is None or is_list and types[type_id]["k"] != "list":
                    return ""
                found.add(types[type_id]["elem"] if is_list else type_id)
        return (_shown_item(types, found.pop()) or "") if len(found) == 1 else ""

    @staticmethod
    def empty() -> "AnalysisContext":
        """Return a fresh context with no annotations."""
        return AnalysisContext()


# ---------------------------------------------------------------------------
# Analysis passes
# ---------------------------------------------------------------------------

class ScopeTracker(ast.NodeVisitor):
    """Track variable assignments per scope to detect mutability and redefinitions."""

    # Names of methods, of classes in the file being processed, that change `self`.
    mutating_methods: Set[str] = set()
    # For each function of the file that changes a parameter in place: the positions of
    # those parameters. The backend passes them with `mut`, so the caller's variable
    # needs `mut` too.
    mutating_functions: Dict[str, Set[int]] = {}

    def __init__(self):
        self.scopes: List[Dict[str, List[ast.AST]]] = [{}]
        self.mutable: Set[str] = set()

    def _current(self) -> Dict[str, List[ast.AST]]:
        return self.scopes[-1]

    def _record_assign(self, name: str, node: ast.AST):
        scope = self._current()
        if name not in scope:
            scope[name] = []
        scope[name].append(node)
        if len(scope[name]) > 1:
            self.mutable.add(name)

    def visit_AugAssign(self, node: ast.AugAssign):
        # `x[i] += 1` and `self.x += 1` store into x and self as `x[i] = ...`
        # and `self.x = ...` do, so they need the same `mut`.
        self._check_subscript_assign(node.target)
        for name in _extract_names(node.target):
            self._record_assign(name, node)
            self.mutable.add(name)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign):
        if node.target:
            if node.value is not None:
                # `self.x: T = v` stores into self as `self.x = v` does
                self._check_subscript_assign(node.target)
            for name in _extract_names(node.target):
                self._record_assign(name, node)
        self.generic_visit(node)

    def visit_For(self, node: ast.For):
        for name in _extract_names(node.target):
            self._record_assign(name, node)
            self.mutable.add(name)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        """Detect mutating method calls like x.append(), x.insert(), etc."""
        _MUTATING_METHODS = {
            'append', 'insert', 'remove', 'extend',
            'sort', 'reverse', 'pop', 'clear',
        }
        if (isinstance(node.func, ast.Attribute) and node.func.attr in _MUTATING_METHODS
                and getattr(node.func.value, "_ref_items", False)):
            self._check_subscript_assign(node.func.value)
        # A method of a class in this file that changes its object changes the caller's
        # variable too: `c.add(1)` needs `mut c` as `c.total += 1` does.
        if (isinstance(node.func, ast.Attribute)
                and (node.func.attr in _MUTATING_METHODS
                     or node.func.attr in self.mutating_methods)
                and isinstance(node.func.value, ast.Name)):
            self.mutable.add(node.func.value.id)
            self._record_assign(node.func.value.id, node)
        # `self.items.append(x)` and `self.items.pop()` change self through its field.
        elif (isinstance(node.func, ast.Attribute)
                and (node.func.attr in _MUTATING_METHODS or node.func.attr == 'pop')
                and isinstance(node.func.value, ast.Attribute)
                and isinstance(node.func.value.value, ast.Name)
                and node.func.value.value.id == 'self'):
            self.mutable.add('self')
            self._record_assign('self', node)
        # `groups[key].append(x)` changes `groups` through its element.
        elif (isinstance(node.func, ast.Attribute)
                and node.func.attr in _MUTATING_METHODS
                and isinstance(node.func.value, ast.Subscript)):
            root = node.func.value
            while isinstance(root, ast.Subscript):
                root = root.value
            if isinstance(root, ast.Attribute) and isinstance(root.value, ast.Name) \
                    and root.value.id == 'self':
                root = root.value
            if isinstance(root, ast.Name):
                self.mutable.add(root.id)
                self._record_assign(root.id, node)
        # `random.shuffle(xs)` reorders xs in place.
        if ((isinstance(node.func, ast.Attribute) and node.func.attr == 'shuffle'
                and isinstance(node.func.value, ast.Name) and node.func.value.id == 'random')
                or getattr(node.func, '_math_member', '') == 'random.shuffle') \
                and node.args:
            if isinstance(node.args[0], ast.Name):
                self.mutable.add(node.args[0].id)
                self._record_assign(node.args[0].id, node)
            elif getattr(node.args[0], '_ref_items', False):
                self._check_subscript_assign(node.args[0])
        # `f(xs)` where f changes that parameter in place: `xs` is passed with `mut`.
        if isinstance(node.func, ast.Name) and node.func.id in self.mutating_functions \
                and not any(isinstance(arg, ast.Starred) for arg in node.args):
            for index in self.mutating_functions[node.func.id]:
                if index < len(node.args) and isinstance(node.args[index], ast.Name):
                    # A shared default already passed by reference never needs a mut argument.
                    arg = node.args[index]
                    if getattr(arg, "_shared_default", False) and getattr(arg, "_ref_vtype", ""):
                        continue
                    self.mutable.add(node.args[index].id)
                    self._record_assign(node.args[index].id, node)
        self.generic_visit(node)

    def visit_Delete(self, node: ast.Delete):
        """Process del statement - don't mark as mutable since @[translated] relaxes this."""
        for target in node.targets:
            # A checked dict deletion changes the object as a store into its field does.
            if isinstance(target, ast.Subscript) and (getattr(target.value, '_ref_items', False)
                    or isinstance(target.value, ast.Attribute) and getattr(target, '_key_read', '')):
                self._check_subscript_assign(target)
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute):
        if getattr(node, "_bound_append", "") == "list":
            self.mutable.add(node.value.id)
        self.generic_visit(node)

    def _check_subscript_assign(self, target: ast.AST):
        """A store into an element or attribute makes the variable it starts from
        mutable: x[i] = ..., x[i:j] = ..., x.attr = ..., and nested stores such as
        x[i][j] = ... or self.items[0] = ..., which reach x or self through more
        than one subscript or attribute. A store straight into a slice
        (x[:][0] = ...) changes only the copy, so it leaves x unchanged; one that
        goes on into the copy's elements (grid[:][0][0] = ...) reaches the
        original rows, so it still counts."""
        if isinstance(target, (ast.Subscript, ast.Attribute)):
            container = target.value
            if isinstance(container, ast.Subscript) and isinstance(container.slice, ast.Slice):
                return
            root = container
            while isinstance(root, (ast.Subscript, ast.Attribute)):
                root = root.value
            if isinstance(root, ast.Name):
                self.mutable.add(root.id)
                self._record_assign(root.id, target)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for elt in target.elts:
                self._check_subscript_assign(elt)

    def visit_Assign(self, node: ast.Assign):
        for target in node.targets:
            self._check_subscript_assign(target)
            for name in _extract_names(target):
                self._record_assign(name, node)
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self.scopes.append({})
        self.generic_visit(node)
        self.scopes.pop()

    visit_AsyncFunctionDef = visit_FunctionDef


def _extract_names(node: ast.AST) -> List[str]:
    """Extract all Name ids from an assignment target."""
    if isinstance(node, ast.Name):
        return [node.id]
    if isinstance(node, (ast.Tuple, ast.List)):
        names = []
        for elt in node.elts:
            names.extend(_extract_names(elt))
        return names
    if isinstance(node, ast.Starred):
        return _extract_names(node.value)
    return []


def _is_void_function(node: ast.FunctionDef) -> bool:
    """Check if a function never returns a value."""
    if getattr(node, "_main_guard", False):
        return True
    # If there's a return type annotation, it's not void
    if node.returns is not None:
        return False
    for child in ast.walk(node):
        if isinstance(child, ast.Return) and child.value is not None:
            return False
        if isinstance(child, ast.Yield) or isinstance(child, ast.YieldFrom):
            return False
    return True


def _is_generator(node: ast.FunctionDef) -> bool:
    if getattr(node, "_main_guard", False):
        return False
    for child in ast.walk(node):
        if isinstance(child, (ast.Yield, ast.YieldFrom)):
            return True
    return False


def _infer_type_from_value(node: ast.AST) -> str:
    """Infer a type string from a value expression."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool):
            return "bool"
        if isinstance(node.value, int):
            return "int"
        if isinstance(node.value, float):
            return "float"
        if isinstance(node.value, str):
            return "str"
    if isinstance(node, ast.List):
        return "list"
    if isinstance(node, ast.Dict):
        return "dict"
    # For None literal (ast.Constant with value=None)
    if isinstance(node, ast.Constant) and node.value is None:
        return ""
    return ""


def _infer_homogeneous_dict_value_type(node: ast.Dict) -> str:
    """Infer dict value type when all values share a simple primitive type."""
    value_types: Set[str] = set()
    for v in node.values:
        if v is None:
            continue
        typ = _infer_type_from_value(v)
        if typ:
            value_types.add(typ)
    if len(value_types) == 1:
        return next(iter(value_types))
    return ""


def _normalize_inferred_type_name(typ: str) -> str:
    if typ == "str":
        return "string"
    if typ == "float":
        return "f64"
    return typ


def _infer_nested_function_type(fn: ast.FunctionDef) -> str:
    """Infer a V-style function type for a nested function definition."""
    param_types: List[str] = []
    for a in fn.args.args:
        if a.annotation is not None:
            ann = _annotation_to_str(a.annotation)
            param_types.append(_normalize_inferred_type_name(ann if ann else "Any"))
        else:
            param_types.append("Any")

    if fn.returns is not None:
        ret = _annotation_to_str(fn.returns)
        ret_type = _normalize_inferred_type_name(ret if ret else "Any")
    else:
        inferred = _infer_return_type(fn)
        ret_type = inferred if inferred else "Any"

    return f"fn ({', '.join(param_types)}) {ret_type}"


def _collect_returns_excluding_nested(node: ast.FunctionDef) -> List[ast.Return]:
    """Collect return statements in a function body, excluding nested functions."""

    class ReturnCollector(ast.NodeVisitor):
        def __init__(self):
            self.returns: List[ast.Return] = []

        def visit_Return(self, n: ast.Return):
            self.returns.append(n)

        def visit_FunctionDef(self, n: ast.FunctionDef):
            # Skip nested functions when inferring parent return type.
            return

        visit_AsyncFunctionDef = visit_FunctionDef

    collector = ReturnCollector()
    for stmt in node.body:
        collector.visit(stmt)
    return collector.returns


def _merge_local_type(local_types: Dict[str, str], name: str, typ: str):
    """Merge a discovered local type conservatively.

    If conflicting types are seen for the same name, clear inference for that name.
    """
    prev = local_types.get(name, "")
    if not prev:
        local_types[name] = typ
        return
    if prev != typ:
        local_types.pop(name, None)


def _collect_local_assignment_types_from_stmts(
    stmts: List[ast.stmt],
    local_types: Dict[str, str],
    local_dict_value_types: Dict[str, str],
):
    """Collect simple assignment type hints from nested blocks in a function body."""
    for stmt in stmts:
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
            name = stmt.targets[0].id
            typ = _infer_type_from_value(stmt.value)
            if typ:
                _merge_local_type(local_types, name, typ)
            if isinstance(stmt.value, ast.Dict):
                dict_value_typ = _infer_homogeneous_dict_value_type(stmt.value)
                if dict_value_typ:
                    prev = local_dict_value_types.get(name, "")
                    if not prev:
                        local_dict_value_types[name] = dict_value_typ
                    elif prev != dict_value_typ:
                        local_dict_value_types.pop(name, None)
        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name) and stmt.annotation is not None:
            ann = _annotation_to_str(stmt.annotation)
            if ann:
                _merge_local_type(local_types, stmt.target.id, _normalize_inferred_type_name(ann))
            if isinstance(stmt.value, ast.Dict):
                dict_value_typ = _infer_homogeneous_dict_value_type(stmt.value)
                if dict_value_typ:
                    prev = local_dict_value_types.get(stmt.target.id, "")
                    if not prev:
                        local_dict_value_types[stmt.target.id] = dict_value_typ
                    elif prev != dict_value_typ:
                        local_dict_value_types.pop(stmt.target.id, None)
        elif isinstance(stmt, ast.If):
            _collect_local_assignment_types_from_stmts(stmt.body, local_types, local_dict_value_types)
            _collect_local_assignment_types_from_stmts(stmt.orelse, local_types, local_dict_value_types)
        elif isinstance(stmt, (ast.For, ast.AsyncFor, ast.While)):
            _collect_local_assignment_types_from_stmts(stmt.body, local_types, local_dict_value_types)
            _collect_local_assignment_types_from_stmts(stmt.orelse, local_types, local_dict_value_types)
        elif isinstance(stmt, (ast.With, ast.AsyncWith)):
            _collect_local_assignment_types_from_stmts(stmt.body, local_types, local_dict_value_types)
        elif isinstance(stmt, ast.Try):
            _collect_local_assignment_types_from_stmts(stmt.body, local_types, local_dict_value_types)
            _collect_local_assignment_types_from_stmts(stmt.orelse, local_types, local_dict_value_types)
            _collect_local_assignment_types_from_stmts(stmt.finalbody, local_types, local_dict_value_types)
            for h in stmt.handlers:
                _collect_local_assignment_types_from_stmts(h.body, local_types, local_dict_value_types)


def _infer_return_type(node: ast.FunctionDef) -> str:
    """Infer the return type from a function's return statements.

    Returns a type string (e.g., 'int', 'bool', 'string') if all returns
    consistently resolve to one type. Returns empty string when inference is
    ambiguous.
    """
    if node.returns is not None:
        return ""

    # Track simple local assignment types to resolve `return name` and
    # `return mapping[key]` patterns.
    local_types: Dict[str, str] = {}
    local_dict_value_types: Dict[str, str] = {}
    nested_function_types: Dict[str, str] = {}
    for stmt in node.body:
        if isinstance(stmt, ast.FunctionDef):
            nested_function_types[stmt.name] = _infer_nested_function_type(stmt)

    _collect_local_assignment_types_from_stmts(node.body, local_types, local_dict_value_types)
    for name, typ in getattr(node, "_condition_walrus_hints", {}).items():
        local_types.setdefault(name, typ)

    return_types: Set[str] = set()
    saw_none_return = False
    for ret_stmt in _collect_returns_excluding_nested(node):
        if ret_stmt.value is None:
            continue

        expr = ret_stmt.value

        if isinstance(expr, ast.Constant) and expr.value is None:
            saw_none_return = True
            continue

        # Comparisons return bool; boolean operations return a selected operand.
        if isinstance(expr, ast.Compare):
            return_types.add("bool")
            continue

        typ = _infer_type_from_value(expr)
        if typ:
            return_types.add(typ)
            continue

        if isinstance(expr, ast.Name):
            local_typ = local_types.get(expr.id, "")
            if local_typ:
                return_types.add(local_typ)
                continue
            nested_fn_typ = nested_function_types.get(expr.id, "")
            if nested_fn_typ:
                return_types.add(nested_fn_typ)
                continue
            return ""

        if isinstance(expr, ast.Subscript) and isinstance(expr.value, ast.Name):
            value_typ = local_dict_value_types.get(expr.value.id, "")
            if value_typ:
                return_types.add(value_typ)
                continue
            return ""

        # Keep inference conservative for calls and complex expressions.
        return ""

    if not return_types or len(return_types) > 1:
        return ""

    ret = next(iter(return_types))
    if ret == "str":
        return "string"
    return ret


def _has_main_guard(tree: ast.Module) -> Optional[ast.If]:
    """Find `if __name__ == "__main__":` at the module level."""
    for node in tree.body:
        if isinstance(node, ast.If):
            test = node.test
            if (isinstance(test, ast.Compare)
                    and isinstance(test.left, ast.Name)
                    and test.left.id == "__name__"
                    and len(test.ops) == 1
                    and isinstance(test.ops[0], ast.Eq)
                    and len(test.comparators) == 1
                    and isinstance(test.comparators[0], ast.Constant)
                    and test.comparators[0].value == "__main__"):
                return node
    return None


def _rewrite_main_guard(tree: ast.Module) -> ast.Module:
    """Replace `if __name__ == "__main__":` with `def main():`.

    If the module already defines a `def main()`, rename it to `main_func()`
    and update any calls to `main()` inside the guard body accordingly.
    """
    guard = _has_main_guard(tree)
    if guard is None:
        return tree

    # Check if there's already a def main() at module level
    has_existing_main = any(
        isinstance(node, ast.FunctionDef) and node.name == "main"
        for node in tree.body if node is not guard
    )

    if has_existing_main:
        # Rename existing def main() -> def main_func()
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name == "main":
                node.name = "main_func"

        # Rename calls to main() -> main_func() in the guard body
        _rename_calls(guard, "main", "main_func")

    main_func = ast.FunctionDef(
        name="main",
        args=ast.arguments(
            posonlyargs=[], args=[], kwonlyargs=[],
            kw_defaults=[], defaults=[], vararg=None, kwarg=None,
        ),
        body=guard.body,
        decorator_list=[],
        returns=None,
        type_params=[],
        lineno=guard.lineno,
        col_offset=guard.col_offset,
        end_lineno=guard.end_lineno,
        end_col_offset=guard.end_col_offset,
    )
    main_func._main_guard = True

    new_body = []
    for node in tree.body:
        if node is guard:
            new_body.append(main_func)
        else:
            new_body.append(node)
    tree.body = new_body
    return tree


def _rename_calls(node: ast.AST, old_name: str, new_name: str):
    """Rename all calls to `old_name()` to `new_name()` within a node."""
    for child in ast.walk(node):
        if (isinstance(child, ast.Call)
                and isinstance(child.func, ast.Name)
                and child.func.id == old_name):
            child.func.id = new_name


def _plan_condition_walruses(tree: ast.Module):
    """Select broken if conditions without changing already working lowering.

    Only the operators handled by the backend's statement lowering are selected.
    Names belong to the surrounding module or function, not to a generated block.
    Literal type hints are limited to selected locals with no other bindings.
    """
    nested_expressions = (ast.Lambda, ast.ListComp, ast.SetComp,
                          ast.DictComp, ast.GeneratorExp)
    function_scopes = (ast.FunctionDef, ast.AsyncFunctionDef)
    nested_scopes = function_scopes + (ast.ClassDef, ast.Lambda)
    try_nodes = (ast.Try, getattr(ast, "TryStar", ast.Try))
    external_names: Set[str] = set()

    def contains(expr):
        if isinstance(expr, ast.NamedExpr):
            return True
        if isinstance(expr, nested_expressions):
            return False
        return any(contains(child) for child in ast.iter_child_nodes(expr))

    def supported(expr):
        if not contains(expr):
            return True
        if not isinstance(expr, (ast.NamedExpr, ast.UnaryOp, ast.BinOp,
                                 ast.BoolOp, ast.Compare)):
            return False
        if isinstance(expr, ast.NamedExpr):
            if not isinstance(expr.target, ast.Name):
                return False
        return all(supported(child) for child in ast.iter_child_nodes(expr))

    def emitted_walrus(expr):
        # The existing comparison visitor ignores links after the first one.
        if isinstance(expr, ast.Compare):
            return (emitted_walrus(expr.left)
                    or any(emitted_walrus(c) for c in expr.comparators[:1]))
        if isinstance(expr, ast.NamedExpr):
            return True
        if isinstance(expr, nested_expressions):
            return False
        return any(emitted_walrus(child) for child in ast.iter_child_nodes(expr))

    def legacy_left(test):
        return isinstance(test, ast.Compare) and isinstance(test.left, ast.NamedExpr)

    def select(node, bound, is_elif):
        if not emitted_walrus(node.test) or not supported(node.test):
            return False
        names = []
        targets(node.test, names)
        if external_names.intersection(names):
            return False
        if legacy_left(node.test):
            named = node.test.left
            if not emitted_walrus(named.value) and not emitted_walrus(node.test.comparators[0]):
                return is_elif or named.target.id in bound
        return True

    def targets(expr, names):
        if isinstance(expr, nested_expressions):
            return
        if isinstance(expr, ast.NamedExpr) and expr.target.id not in names:
            names.append(expr.target.id)
        for child in ast.iter_child_nodes(expr):
            targets(child, names)

    def assignment_binds(node):
        value = node.value
        if isinstance(value, ast.Call):
            if isinstance(value.func, (ast.Name, ast.Attribute)):
                name = value.func.id if isinstance(value.func, ast.Name) else value.func.attr
                if name == "TypeVar":
                    return False
            if (len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                    and isinstance(value.func, ast.Name) and value.func.id == "namedtuple"):
                return False
        if isinstance(value, ast.Subscript) and isinstance(value.value, (ast.Name, ast.Attribute)):
            name = value.value.id if isinstance(value.value, ast.Name) else value.value.attr
            if name == "Literal":
                return False
        return not (len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                    and node.targets[0].id == "__all__" and isinstance(value, ast.List))

    blocks = {}
    scope_of = {}

    def note_blocks(scope):
        compound = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith) + try_nodes
        if hasattr(ast, "Match"):
            compound += (ast.Match,)

        def walk(node, block):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, nested_scopes):
                    continue
                if isinstance(child, ast.If):
                    blocks[id(child)] = block
                    scope_of[id(child)] = scope
                walk(child, child if isinstance(child, compound) else block)

        walk(scope, None)

    def hoists_alone(node):
        """True when the backend hoists this bare walrus on its own line and
        that is enough: the target is not `_`, and nothing reads it outside the
        block the hoisted line lands in. Otherwise the name is declared at the
        top of the scope like every other walrus in a condition."""
        test = node.test
        if not (isinstance(test, ast.NamedExpr) and getattr(test, "_hoist", False)):
            return False
        name = test.target.id
        if name == "_":
            return False
        block = blocks.get(id(node))
        if block is None:
            return True
        inside = {id(n) for n in ast.walk(block)}
        return not any(isinstance(n, ast.Name) and n.id == name and isinstance(n.ctx, ast.Load)
                       and id(n) not in inside for n in ast.walk(scope_of[id(node)]))

    def scan(body, bound, names, is_elif=False):
        for node in body:
            if isinstance(node, ast.If):
                hoisted = not is_elif and hoists_alone(node)
                if not hoisted and select(node, bound, is_elif):
                    node._lower_condition_walrus = True
                    targets(node.test, names)
                scan(node.body, set(bound), names)
                elif_tail = len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If)
                scan(node.orelse, set(bound), names, elif_tail)
                if legacy_left(node.test):
                    bound.update(_extract_names(node.test.left.target))
            elif isinstance(node, (ast.For, ast.AsyncFor)):
                scan(node.body, bound | set(_extract_names(node.target)), names)
                scan(node.orelse, set(bound), names)
            elif isinstance(node, ast.While):
                scan(node.body, set(bound), names)
                infinite = isinstance(node.test, ast.Constant) and node.test.value is True
                if not infinite and not legacy_left(node.test):
                    scan(node.orelse, set(bound), names)
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                inner = set(bound)
                for item in node.items:
                    if item.optional_vars is not None:
                        inner.update(_extract_names(item.optional_vars))
                scan(node.body, inner, names)
            elif isinstance(node, try_nodes):
                # The backend emits finally as a defer before the try body.
                # Except handlers and try/else have no generated statement body.
                scan(node.finalbody, set(bound), names)
                scan(node.body, bound, names)
            elif hasattr(ast, "Match") and isinstance(node, ast.Match):
                for arm in node.cases:
                    scan(arm.body, set(bound), names)
            elif isinstance(node, ast.Assign) and assignment_binds(node):
                for target in node.targets:
                    bound.update(_extract_names(target))
            elif isinstance(node, ast.AnnAssign):
                bound.update(_extract_names(node.target))

    def literal_hints(scope, names, parameters):
        hints = {}
        conflicts = set(parameters)

        def visit(node):
            if isinstance(node, ast.NamedExpr):
                name = node.target.id
                typ = _infer_type_from_value(node.value) if isinstance(node.value, ast.Constant) else ""
                if typ not in ("bool", "int", "float", "str") or hints.get(name, typ) != typ:
                    conflicts.add(name)
                else:
                    hints[name] = typ
                visit(node.value)
                return
            if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                conflicts.add(node.id)
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                conflicts.update(a.asname or a.name.split(".")[0] for a in node.names)
                if any(a.name == "*" for a in node.names):
                    conflicts.update(names)
            if isinstance(node, (ast.Global, ast.Nonlocal)):
                conflicts.update(node.names)
            if isinstance(node, (ast.ExceptHandler,) + function_scopes + (ast.ClassDef,)):
                if node.name:
                    conflicts.add(node.name)
            if isinstance(node, function_scopes):
                for declaration in ast.walk(node):
                    if isinstance(declaration, (ast.Global, ast.Nonlocal)):
                        conflicts.update(declaration.names)
            if type(node).__name__ in ("MatchAs", "MatchStar") and node.name:
                conflicts.add(node.name)
            if type(node).__name__ == "MatchMapping" and node.rest:
                conflicts.add(node.rest)
            for field_name, value in ast.iter_fields(node):
                if isinstance(node, nested_scopes) and field_name == "body":
                    continue
                children = value if isinstance(value, list) else [value]
                for child in children:
                    if isinstance(child, ast.AST):
                        visit(child)

        for statement in scope.body:
            visit(statement)
        return {name: hints[name] for name in names if name in hints and name not in conflicts}

    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            node._lower_condition_walrus = False
    scopes = [tree] + [node for node in ast.walk(tree) if isinstance(node, function_scopes)]
    for scope in scopes:
        external_names = set()
        pending = list(scope.body)
        while pending:
            node = pending.pop()
            if isinstance(node, (ast.Global, ast.Nonlocal)):
                external_names.update(node.names)
            elif not isinstance(node, nested_scopes):
                pending.extend(ast.iter_child_nodes(node))
        parameters = []
        if isinstance(scope, function_scopes):
            parameters = [arg.arg for arg in _all_args(scope.args)]
            parameters += [arg.arg for arg in (scope.args.vararg, scope.args.kwarg) if arg is not None]
        names = []
        note_blocks(scope)
        scan(scope.body, set(parameters), names)
        scope._condition_walrus_names = names
        scope._condition_walrus_hints = (literal_hints(scope, names, parameters)
                                         if isinstance(scope, function_scopes) else {})


def _extract_docstring(tree: ast.Module) -> Optional[str]:
    """Extract module-level docstring."""
    if (tree.body
            and isinstance(tree.body[0], ast.Expr)
            and isinstance(tree.body[0].value, ast.Constant)
            and isinstance(tree.body[0].value.value, str)):
        return tree.body[0].value.value
    return None


def _binding_keys(scope: ast.AST, skip: Set[int], into_functions: bool = True) -> Set[str]:
    """The names bound anywhere under `scope` (stores and deletes, parameters,
    def and class names, imports, except-as, global and nonlocal, match
    captures), as loose V spellings: lowercased with outer underscores
    stripped, so names V would spell alike (`_tag`, `tag_`) collide. Nested
    function bodies count unless `into_functions` is false; then only their
    names, decorators and default values are scanned. `*` stands for a star
    import."""
    match_as = tuple(getattr(ast, n) for n in ("MatchAs", "MatchStar") if hasattr(ast, n))
    match_mapping = getattr(ast, "MatchMapping", None)
    funcs = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
    nodes: List[ast.AST] = []
    stack: List[ast.AST] = [scope]
    while stack:
        n = stack.pop()
        nodes.append(n)
        if n is not scope and isinstance(n, funcs) and not into_functions:
            # Its decorators and default values run in this scope.
            stack.extend(getattr(n, "decorator_list", []))
            stack.extend(n.args.defaults)
            stack.extend(d for d in n.args.kw_defaults if d is not None)
            continue
        stack.extend(ast.iter_child_nodes(n))
    names: List[str] = []
    for n in nodes:
        if id(n) in skip:
            continue
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            names.append(n.id)
        elif isinstance(n, ast.arg):
            names.append(n.arg)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(n.name)
        elif isinstance(n, ast.alias):
            names.append(n.asname or n.name.split(".")[0])
        elif isinstance(n, ast.ExceptHandler) and n.name:
            names.append(n.name)
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            names.extend(n.names)
        elif match_as and isinstance(n, match_as) and n.name:
            names.append(n.name)
        elif match_mapping is not None and isinstance(n, match_mapping) and n.rest:
            names.append(n.rest)
    return {x if x == "*" else x.lower().strip("_") for x in names}


def _share_list_defaults(tree: ast.Module, table: symbols.SymbolTable) -> bool:
    """Keep one list at the definition site when all calls are visible in main."""
    candidates = []
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef) or fn.decorator_list or getattr(fn, "type_params", ()):
            continue
        args = fn.args
        if (len(args.defaults) != 1 or args.posonlyargs or args.kwonlyargs or args.vararg
                or args.kwarg or not isinstance(args.defaults[0], ast.List)):
            continue
        key = getattr(fn, "_binding", None)
        if (key is not None and not table.bindings[key].rebound
                and args.args[-1].annotation is not None
                and _unparse_expr(args.args[-1].annotation) == "list[int]"
                and all(isinstance(e, ast.Constant) and type(e.value) is int
                        and 0 <= e.value <= 2147483647 for e in args.defaults[0].elts)):
            candidates.append(fn)
    if not candidates:
        return False
    taken = _binding_keys(tree, set())
    if "*" in taken or any(b.name in ("list", "int") for b in table.bindings):
        return False
    uses: Dict[str, List[ast.Name]] = {fn.name: [] for fn in candidates}
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.Name):
                taken.add(_v_spelling(child.id))
                if child.id not in uses:
                    continue
                uses[child.id].append(child)
            elif not isinstance(child, (ast.Call, ast.stmt)):
                continue
            parents[child] = node

    def calls_to_fill(fn: ast.FunctionDef) -> List[ast.Call]:
        calls = []
        params = fn.args.args
        for name in uses[fn.name]:
            call = parents[name]
            if (not isinstance(call, ast.Call) or call.func is not name
                    or getattr(name, "_binding", None) != fn._binding
                    or name.lineno <= fn.end_lineno
                    or any(isinstance(a, ast.Starred) for a in call.args)):
                return []
            stmt = parents[call]
            while isinstance(stmt, ast.Call):
                stmt = parents[stmt]
            if not (isinstance(stmt, (ast.Expr, ast.Assign, ast.AnnAssign)) and parents[stmt] is tree):
                return []
            if len(call.args) == len(params) and not call.keywords:
                continue
            if len(call.args) != len(params) - 1:
                return []
            if call.keywords and (len(call.keywords) != 1 or call.keywords[0].arg != params[-1].arg):
                return []
            calls.append(call)
        return calls

    shared = {}
    index = 0
    changed = False
    for fn in candidates:
        calls = calls_to_fill(fn)
        if not calls:
            continue
        # Reassigning a parameter only changes the function's local name.
        # A mutation of a shared list still goes through its list reference.
        param = fn.args.args[-1]
        if table.bindings[param._binding].rebound:
            param._local_sequence_rebind = True
        missing = []
        for call in calls:
            changed = True
            if call.keywords:
                # The last argument stays last. Positional mutation tracking can now see it.
                call.args.append(call.keywords.pop().value)
            else:
                missing.append(call)
        if not missing:
            continue
        while True:
            index += 1
            name = f"py2v_default_{index}"
            if name not in taken:
                break
        value = fn.args.defaults.pop()
        decl = ast.AnnAssign(target=ast.Name(id=name, ctx=ast.Store()),
                             annotation=copy.deepcopy(fn.args.args[-1].annotation),
                             value=value, simple=1)
        shared[fn] = ast.fix_missing_locations(ast.copy_location(decl, fn))
        for call in missing:
            arg = ast.copy_location(ast.Name(id=name, ctx=ast.Load()), call)
            arg._shared_default = True
            call.args.append(arg)
    if shared:
        tree.body = [part for stmt in tree.body
                     for part in ([stmt, shared[stmt]] if stmt in shared else [stmt])]
    return changed


def _mark_isinstance_subjects(tree: ast.Module) -> None:
    """Set `_subject_class` on each `isinstance(name, ...)` call whose `name`
    is a parameter of the function the call is in, annotated with one of the
    builtin classes a V type stands for: `int`, `float`, `str`, `bool`, `list`
    or `dict`, or `List`/`Dict` from `typing`, subscripted or not. The value is
    that class name, and the backend decides the call from it.

    The parameter must be bound nowhere else in the function: not assigned,
    not a loop, comprehension, `with`, `except`, walrus or `del` target, not a
    parameter of a nested function or lambda, not a `def`, `class`, import,
    `global`, `nonlocal` or match capture; except that every other binding may
    lie in a statement of the function's body after the one holding the call
    (a call not inside a lambda or generator expression): those statements run
    in order, once, so the call still sees the argument.
    A second-argument class may also be `tuple`, `set` or `bytes`, and so may
    the annotation.

    Also marked: `isinstance(x, ...)` where `x` is the target of a `for` loop
    or comprehension over such a parameter (bound nowhere else at all)
    annotated `list[C]` with C one of the plain classes, the call is in the
    loop's body or the comprehension, and `x` is bound nowhere else in the
    function except by other such loops of the same class C (for a
    comprehension: nowhere else in the comprehension).
    Not marked either: a parameter
    whose default is `None`, positional-only parameters, `*args` and
    `**kwargs`, and a call in the function's own default values, decorators
    or annotations (those see the scope outside).
    Nothing is marked in a module that binds one of the six class names or
    `isinstance` in any way, or has a star import. Module-level code is never
    marked."""
    fn_types = (ast.FunctionDef, ast.AsyncFunctionDef)
    plain_classes = ("int", "float", "str", "bool", "list", "dict", "tuple", "set", "bytes")
    builtin_names = plain_classes + ("isinstance",)
    comprehensions = (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)

    def bound_names(node: ast.AST) -> List[str]:
        """The names `node` itself binds, however it binds them."""
        if isinstance(node, ast.Name):
            return [] if isinstance(node.ctx, ast.Load) else [node.id]
        if isinstance(node, ast.arg):
            return [node.arg]
        if isinstance(node, fn_types + (ast.ClassDef,)):
            return [node.name]
        if isinstance(node, ast.alias):
            return [(node.asname or node.name).split(".")[0]]
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            return list(node.names)
        if isinstance(node, ast.ExceptHandler):
            return [node.name] if node.name else []
        if type(node).__name__ in ("MatchAs", "MatchStar"):
            return [node.name] if node.name else []
        if type(node).__name__ == "MatchMapping":
            return [node.rest] if node.rest else []
        return []

    # `List` and `Dict` count only as imported from typing, under their own
    # names, and `typing.List` only through `import typing`.
    typing_modules = set()
    typing_classes = set()
    for node in ast.walk(tree):
        if any(name in builtin_names for name in bound_names(node)):
            return
        if isinstance(node, ast.ImportFrom):
            if any(a.name == "*" for a in node.names):
                return
            if node.module == "typing" and node.level == 0:
                typing_classes.update(a.name for a in node.names
                                      if a.name in ("List", "Dict") and a.asname is None)
        elif isinstance(node, ast.Import):
            typing_modules.update(a.asname or a.name for a in node.names if a.name == "typing")
    module_names = [name for node in ast.walk(tree) for name in bound_names(node)]
    for name in list(typing_classes) + list(typing_modules):
        # Bound once, by that import.
        if module_names.count(name) != 1:
            typing_classes.discard(name)
            typing_modules.discard(name)

    def annotation_class(annotation: Optional[ast.AST]) -> str:
        base = annotation.value if isinstance(annotation, ast.Subscript) else annotation
        if isinstance(base, ast.Name):
            if base.id in plain_classes:
                return base.id
            if base.id in typing_classes:
                return base.id.lower()
        elif (isinstance(base, ast.Attribute) and base.attr in ("List", "Dict")
              and isinstance(base.value, ast.Name) and base.value.id in typing_modules):
            return base.attr.lower()
        return ""

    def element_class(annotation: Optional[ast.AST]) -> str:
        """C for an annotation `list[C]` or `List[C]`, C a plain class."""
        if (isinstance(annotation, ast.Subscript) and annotation_class(annotation) == "list"
                and isinstance(annotation.slice, ast.Name)
                and annotation.slice.id in plain_classes):
            return annotation.slice.id
        return ""

    def count_bindings(root: ast.AST, name: str) -> int:
        return sum(bound_names(node).count(name) for node in ast.walk(root))

    def loop_subject_class(fn: ast.AST, call: ast.Call) -> str:
        """The class of a `for` or comprehension target iterating a parameter
        annotated `list[C]`, for a call inside that loop."""
        name = call.args[0].id

        def iterated(iterable: ast.AST) -> str:
            # A slice of a list holds elements of the list.
            if isinstance(iterable, ast.Subscript) and isinstance(iterable.slice, ast.Slice):
                iterable = iterable.value
            if not isinstance(iterable, ast.Name) or iterable.id == name:
                return ""
            param = next((a for a in fn.args.args + fn.args.kwonlyargs if a.arg == iterable.id), None)
            if param is None or not subject_class(fn, iterable.id, None):
                return ""
            return element_class(param.annotation)

        def holds(root: ast.AST) -> bool:
            return any(node is call for node in ast.walk(root))

        for node in ast.walk(fn):
            if isinstance(node, comprehensions) and holds(node):
                # The innermost comprehension binding the name is the one the call reads.
                inner = [c for c in ast.walk(node) if c is not node
                         and isinstance(c, comprehensions) and holds(c)
                         and count_bindings(c, name)]
                if inner or count_bindings(node, name) != 1:
                    continue
                for generator in node.generators:
                    if isinstance(generator.target, ast.Name) and generator.target.id == name:
                        if count_bindings(node, getattr(generator.iter, "id", "")):
                            return ""
                        return iterated(generator.iter)
        # Every binding of the name is a `for` target over such a parameter,
        # all of one class, and the call is in the body of one of the loops.
        loops = [node for node in ast.walk(fn) if isinstance(node, ast.For)
                 and isinstance(node.target, ast.Name) and node.target.id == name]
        classes = {iterated(loop.iter) for loop in loops}
        if (count_bindings(fn, name) != len(loops) or len(classes) != 1
                or not any(holds(s) for loop in loops for s in loop.body)):
            return ""
        return classes.pop()

    def subject_class(fn: ast.AST, name: str, call: Optional[ast.AST]) -> str:
        args = fn.args
        positional = args.posonlyargs + args.args
        defaults = dict(zip([a.arg for a in positional[len(positional) - len(args.defaults):]],
                            args.defaults))
        defaults.update({a.arg: d for a, d in zip(args.kwonlyargs, args.kw_defaults) if d is not None})
        param = next((a for a in args.args + args.kwonlyargs if a.arg == name), None)
        if param is None:
            return ""
        default = defaults.get(name)
        if isinstance(default, ast.Constant) and default.value is None:
            return ""
        # Statements of the body after the one holding the call may rebind it.
        later: List[ast.stmt] = []
        if call is not None:
            for i, statement in enumerate(fn.body):
                if any(node is call for node in ast.walk(statement)):
                    # A lambda or generator expression may run the call later.
                    lazy = any(isinstance(part, (ast.Lambda, ast.GeneratorExp))
                               and any(node is call for node in ast.walk(part))
                               for part in ast.walk(statement))
                    later = [] if lazy else fn.body[i + 1:]
                    break
        allowed = {id(node) for statement in later for node in ast.walk(statement)}
        for node in ast.walk(fn):
            if (node is not fn and node is not param and id(node) not in allowed
                    and name in bound_names(node)):
                return ""
        return annotation_class(param.annotation)

    def mark(node: ast.AST, fn: Optional[ast.AST]) -> None:
        if (fn is not None and isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name) and node.func.id == "isinstance"
                and len(node.args) == 2 and not node.keywords
                and isinstance(node.args[0], ast.Name)):
            node._subject_class = (subject_class(fn, node.args[0].id, node)
                                   or loop_subject_class(fn, node))
        elif (fn is not None and isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name) and node.func.id == "type"
                and len(node.args) == 1 and not node.keywords
                and isinstance(node.args[0], ast.Name)):
            # A float parameter may hold an int, a list one a tuple: not these.
            cls = subject_class(fn, node.args[0].id, node)
            node._type_class = cls if cls in ("int", "str", "bool") else ""

    def visit(node: ast.AST, fn: Optional[ast.AST]) -> None:
        if isinstance(node, fn_types):
            # Only the body runs with the parameters bound: defaults,
            # decorators and annotations belong to the scope outside.
            for part in node.decorator_list + [node.args] + ([node.returns] if node.returns else []):
                visit(part, fn)
            for statement in node.body:
                visit(statement, node)
        else:
            mark(node, fn)
            for child in ast.iter_child_nodes(node):
                visit(child, fn)

    visit(tree, None)


def _detect_walrus_hoists(tree: ast.Module):
    """Set `_hoist` on each NamedExpr that is the whole test of an `if`: true
    only when nothing else binds its name (in its outermost enclosing function,
    nested functions included, and at module level, the `__main__` guard block
    included since this runs before that block becomes a function; for a
    module-level `if`, anywhere in the file), and no function there without a
    return annotation, nor a lambda, returns the name.
    The transpiler hoists only those; every other walrus keeps its old form."""
    module_keys = _binding_keys(tree, set(), into_functions=False)

    def check(test: ast.NamedExpr, fn: Optional[ast.AST]):
        name = test.target.id
        key = name.lower().strip("_")
        skip = {id(test.target)}
        if fn is None:
            keys = _binding_keys(tree, skip)
        else:
            keys = _binding_keys(fn, skip) | module_keys
        if key in keys or "*" in keys:
            return False
        # No function in that scope (the whole module for a module-level `if`)
        # without a return annotation may return the name, nor any lambda.
        for f in ast.walk(fn if fn is not None else tree):
            if isinstance(f, ast.Lambda):
                values = [f.body]
            elif isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.returns is None:
                values = [r.value for r in ast.walk(f) if isinstance(r, ast.Return) and r.value is not None]
            else:
                continue
            for v in values:
                if any(isinstance(x, ast.Name) and x.id == name for x in ast.walk(v)):
                    return False
        return True

    def walk(node: ast.AST, fn: Optional[ast.AST]):
        for child in ast.iter_child_nodes(node):
            # The scope is the outermost enclosing function: py2v emits a nested
            # function that uses `nonlocal` inline, sharing the outer one's types.
            is_fn = isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
            inner = child if is_fn and fn is None else fn
            if (isinstance(child, ast.If) and isinstance(child.test, ast.NamedExpr)
                    and isinstance(child.test.target, ast.Name)):
                child.test._hoist = check(child.test, fn)
            walk(child, inner)

    walk(tree, None)


def _detect_nesting_levels(tree: ast.Module):
    """Set `level` attribute on For, While, If nodes."""
    def _walk(node, level):
        if isinstance(node, (ast.For, ast.AsyncFor, ast.While, ast.If)):
            node._level = level
            for child in ast.iter_child_nodes(node):
                _walk(child, level + 1)
        elif isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
            for child in ast.iter_child_nodes(node):
                _walk(child, 0)
        else:
            for child in ast.iter_child_nodes(node):
                _walk(child, level)
    _walk(tree, 0)


def _find_redefined_targets(tree: ast.Module) -> Dict[int, List[str]]:
    """
    For Assign nodes, identify targets that are being reassigned
    (previously defined in the same scope).
    Returns a mapping from node id to list of redefined target names.
    """
    result: Dict[int, List[str]] = {}

    def _scan_scope(body: List[ast.stmt]):
        defined: Set[str] = set()
        for node in body:
            if isinstance(node, ast.Assign):
                redefined = []
                new_names = []
                for target in node.targets:
                    for name in _extract_names(target):
                        if name in defined:
                            redefined.append(name)
                        new_names.append(name)
                if redefined:
                    result[id(node)] = redefined
                defined.update(new_names)
            elif isinstance(node, (ast.AnnAssign,)):
                if node.target:
                    defined.update(_extract_names(node.target))
            elif isinstance(node, ast.For):
                defined.update(_extract_names(node.target))
                _scan_scope(node.body)
                _scan_scope(node.orelse)
            elif isinstance(node, ast.While):
                _scan_scope(node.body)
                _scan_scope(node.orelse)
            elif isinstance(node, ast.If):
                _scan_scope(node.body)
                _scan_scope(node.orelse)
            elif isinstance(node, ast.Try):
                _scan_scope(node.body)
                for handler in node.handlers:
                    _scan_scope(handler.body)
                _scan_scope(node.orelse)
                _scan_scope(node.finalbody)
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                _scan_scope(node.body)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # Start fresh scope for function body
                inner_defined: Set[str] = set()
                for arg in node.args.args:
                    inner_defined.add(arg.arg)
                _scan_func_scope(node.body, inner_defined)
            elif isinstance(node, ast.ClassDef):
                _scan_scope(node.body)

    def _scan_func_scope(body: List[ast.stmt], defined: Set[str]):
        for node in body:
            if isinstance(node, ast.Assign):
                redefined = []
                new_names = []
                for target in node.targets:
                    for name in _extract_names(target):
                        if name in defined:
                            redefined.append(name)
                        new_names.append(name)
                if redefined:
                    result[id(node)] = redefined
                defined.update(new_names)
            elif isinstance(node, (ast.AnnAssign,)):
                if node.target:
                    defined.update(_extract_names(node.target))
            elif isinstance(node, ast.For):
                defined.update(_extract_names(node.target))
                _scan_func_scope(node.body, defined)
                _scan_func_scope(node.orelse, defined)
            elif isinstance(node, ast.While):
                _scan_func_scope(node.body, defined)
                _scan_func_scope(node.orelse, defined)
            elif isinstance(node, ast.If):
                _scan_func_scope(node.body, defined)
                _scan_func_scope(node.orelse, defined)
            elif isinstance(node, ast.Try):
                _scan_func_scope(node.body, defined)
                for handler in node.handlers:
                    _scan_func_scope(handler.body, defined)
                _scan_func_scope(node.orelse, defined)
                _scan_func_scope(node.finalbody, defined)
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                _scan_func_scope(node.body, defined)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                inner_defined: Set[str] = set()
                for arg in node.args.args:
                    inner_defined.add(arg.arg)
                _scan_func_scope(node.body, inner_defined)

    _scan_scope(tree.body)
    return result


def _detect_decorator_kind(decorator_list) -> str:
    """Return the decorator kind for a function: staticmethod, classmethod, property,
    setter, or empty string."""
    for d in decorator_list:
        if isinstance(d, ast.Name):
            if d.id == "staticmethod":
                return "staticmethod"
            if d.id == "classmethod":
                return "classmethod"
            if d.id == "property":
                return "property"
        if isinstance(d, ast.Attribute):
            if d.attr == "setter":
                return "setter"
            if d.attr == "property":
                return "property"
    return ""


def _drop_overwritten_definitions(tree: ast.Module) -> None:
    """Drop plain definitions overwritten before anything can read them."""
    for scope in ast.walk(tree):
        if not isinstance(scope, (ast.Module, ast.ClassDef)):
            continue
        if isinstance(scope, ast.ClassDef) and (scope.bases or scope.keywords or scope.decorator_list):
            continue
        definitions = [stmt for stmt in scope.body if isinstance(stmt, ast.FunctionDef)]
        if len(definitions) == len({stmt.name for stmt in definitions}):
            continue
        plain: dict[ast.stmt, str] = {}
        aliases: dict[ast.stmt, tuple[str, str]] = {}
        defined: set[str] = set()
        for stmt in scope.body:
            if isinstance(stmt, ast.FunctionDef):
                args = stmt.args
                if (not stmt.decorator_list and stmt.returns is None and not args.defaults
                        and not any(args.kw_defaults)
                        and all(arg.annotation is None for arg in _all_args(args))
                        and not getattr(stmt, "type_params", [])):
                    plain[stmt] = stmt.name
                    defined.add(stmt.name)
                    continue
            if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Name)
                    and isinstance(stmt.value, ast.Name) and stmt.value.id in defined):
                aliases[stmt] = stmt.targets[0].id, stmt.value.id
                defined.add(stmt.targets[0].id)
                continue
            defined.clear()

        later_writes: set[str] = set()
        discarded: set[ast.stmt] = set()
        for stmt in reversed(scope.body):
            if stmt in plain:
                name = plain[stmt]
                if name in later_writes:
                    discarded.add(stmt)
                later_writes.add(name)
            elif stmt in aliases:
                target, source = aliases[stmt]
                if target in later_writes:
                    discarded.add(stmt)
                else:
                    later_writes.discard(source)
                    later_writes.add(target)
            else:
                later_writes.clear()
        if discarded:
            scope.body = [stmt for stmt in scope.body if stmt not in discarded]


def _lower_colliding_accessors(tree, table, facts):
    """Give colliding descriptor accessors separate names and call them for known receivers.
    A read of a property with no setter or deleter calls its getter."""
    if table is None or facts is None:
        return False
    properties = {}
    classes = {}
    for cls in ast.walk(tree):
        if not isinstance(cls, ast.ClassDef):
            continue
        methods = [stmt for stmt in cls.body if isinstance(stmt, ast.FunctionDef)]
        used = {stmt.name for stmt in methods} | set(_extract_class_declarations(cls))
        bound = {node.name if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                                 ast.ClassDef)) else node.id
                 for stmt in cls.body for node in ast.walk(stmt)
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                 or (isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load))}
        classes[getattr(cls, "_binding", None)] = (cls, used | bound)
        for getter in methods:
            name = getter.name
            if not (len(getter.decorator_list) == 1
                    and isinstance(getter.decorator_list[0], ast.Name)
                    and getter.decorator_list[0].id == "property"
                    and getattr(getter.decorator_list[0], "_binding", None) is None):
                continue
            accessors = {}
            for fn in methods:
                if fn is getter or fn.name != name:
                    continue
                decorators = fn.decorator_list
                if not (len(decorators) == 1 and isinstance(decorators[0], ast.Attribute)
                        and isinstance(decorators[0].value, ast.Name)
                        and decorators[0].value.id == name
                        and decorators[0].attr in ("setter", "deleter")
                        and decorators[0].attr not in accessors):
                    accessors.clear()
                    break
                accessors[decorators[0].attr] = fn
            if len(table.bindings[getter._binding].sites) != len(accessors) + 1:
                continue
            names = {"getter": name}
            if not accessors:
                # a read of a property without accessors calls the getter, which V
                # would read as the method itself
                properties[(cls._binding, name)] = names
                continue
            if "deleter" not in accessors and not (
                    "setter" in accessors and f"set_{name}" in used):
                continue
            for kind, fn in accessors.items():
                candidate = f"py2v_property_{kind}_{name}"
                while candidate in used:
                    candidate += "_"
                used.add(candidate)
                fn.name = candidate
                fn.decorator_list = []
                names[kind] = candidate
            properties[(cls._binding, name)] = names

    if not properties:
        return False

    def chain(binding):
        found = []
        while binding in classes:
            cls, names = classes[binding]
            found.append((binding, cls, names))
            if not cls.bases:
                return found
            if len(cls.bases) != 1 or cls.keywords:
                return []
            binding = getattr(cls.bases[0], "_binding", None)
        return []

    def resolve(target, kind):
        if not isinstance(target, ast.Attribute):
            return None
        typ = getattr(target.value, "_assumed", getattr(target.value, "_type", None))
        if typ is None:
            return None
        fact = facts.types[typ]
        if fact["k"] != "instance":
            return None
        owner = fact["class_binding"]
        if (owner, target.attr) in properties:
            name = properties[(owner, target.attr)].get(kind)
            return (name, classes[owner][0]) if name else None
        if kind != "getter":
            return None
        # A subclass instance reads the getter of its single-base chain, unless a class
        # below the getter's defines again a name of the getter's chain: V would call the
        # base's method or read the base's field where Python uses the subclass's.
        found = chain(owner)
        for i, (binding, cls, names) in enumerate(found):
            if (binding, target.attr) in properties:
                above = set().union(*(names for _, _, names in found[i:]))
                if any((names - {"__init__"}) & above for _, _, names in found[:i]):
                    return None
                return properties[(binding, target.attr)]["getter"], cls
            if target.attr in names:
                return None
        return None

    def method(target, kind):
        found = resolve(target, kind)
        return found[0] if found else None

    def access(target, name, args):
        func = ast.Attribute(value=target.value, attr=name, ctx=ast.Load())
        call = ast.copy_location(ast.Call(func=func, args=args, keywords=[]), target)
        if hasattr(target, "_type"):
            call._type = target._type
        return call

    used = {binding.name for binding in table.bindings}
    serial = 0

    class Lower(ast.NodeTransformer):
        def visit_Attribute(self, node):
            found = resolve(node, "getter") if isinstance(node.ctx, ast.Load) else None
            self.generic_visit(node)
            if not found:
                return node
            call = access(node, found[0], [])
            call._property_owner = found[1]
            return call

        def visit_Assign(self, node):
            target = node.targets[0]
            name = method(target, "setter") if len(node.targets) == 1 else None
            self.generic_visit(node)
            if not name:
                return node
            # Python evaluates the right-hand side before the target receiver.
            if isinstance(node.value, ast.Constant):
                return ast.copy_location(ast.Expr(value=access(target, name, [node.value])), node)
            nonlocal serial
            while True:
                serial += 1
                temporary = f"py2v_property_value_{serial}"
                if temporary not in used:
                    used.add(temporary)
                    break
            save = ast.Assign(targets=[ast.Name(id=temporary, ctx=ast.Store())], value=node.value)
            call = access(target, name, [ast.Name(id=temporary, ctx=ast.Load())])
            return [ast.copy_location(save, node), ast.copy_location(ast.Expr(value=call), node)]

        def visit_Delete(self, node):
            names = [method(target, "deleter") for target in node.targets]
            self.generic_visit(node)
            if not any(names):
                return node
            return [ast.copy_location(ast.Expr(value=access(target, name, [])) if name
                                      else ast.Delete(targets=[target]), node)
                    for target, name in zip(node.targets, names)]

    Lower().visit(tree)
    ast.fix_missing_locations(tree)
    return True


def _plan_overload_definitions(tree):
    """Retain typing overload bodies under distinct, non-operator names.

    Python replaces each @overload definition with a non-callable stub. Only the
    concrete implementation owns the public method or operator spelling in V.
    """
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    used.update(n.name for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
    serial = 0
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if not any((isinstance(d, ast.Name) and d.id == "overload")
                   or (isinstance(d, ast.Attribute) and d.attr == "overload")
                   for d in node.decorator_list):
            continue
        while True:
            serial += 1
            name = f"py2v_overload_{serial}_{node.name.strip('_')}"
            if name not in used:
                break
        used.add(name)
        node._overload_name = name


def _refuse_unsupported_format_fields(tree):
    """Do not paste Python conversions or nested specs into V interpolation.

    Keep the template and every argument in the established unresolved-call
    refusal. The old formatter treated !r as an identifier and a nested closing
    brace as the end of the field, corrupting the remainder of the V function.
    """
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "format" and isinstance(node.func.value, ast.Constant)
                and isinstance(node.func.value.value, str)):
            continue
        try:
            fields = list(Formatter().parse(node.func.value.value))
            unsupported = any(conversion is not None or any(c in spec for c in "{}#")
                              for _, field, spec, conversion in fields if field is not None)
        except ValueError:
            unsupported = True
        if not unsupported:
            continue
        # Keep constant-only calls intact for the later, proof-based text pass.
        # Binding resolution has not run yet, so do not assume calls to float()
        # or set() name their builtins at this point.
        inputs = node.args + [kw.value for kw in node.keywords]
        if (not any(isinstance(part, ast.Call) for arg in inputs for part in ast.walk(arg))
                and _literal_format_text(node) is not None):
            continue
        arguments = [node.func.value] + node.args
        node._format_positional = len(node.args)
        for keyword in node.keywords:
            arguments += [ast.Constant(value=keyword.arg or "**"), keyword.value]
        node.func = ast.copy_location(ast.Name(id="py2v_unsupported_str_format", ctx=ast.Load()),
                                      node.func)
        node.args = arguments
        node.keywords = []


# Mapping of Python dunder names to their V operator/method equivalents.
_DUNDER_V_OP: Dict[str, str] = {
    "__add__": "+",
    "__sub__": "-",
    "__mul__": "*",
    "__truediv__": "/",
    "__floordiv__": "py_floor_div",
    "__mod__": "%",
    "__eq__": "==",
    "__ne__": "py_ne",
    "__lt__": "<",
    "__le__": "py_le",
    "__gt__": "py_gt",
    "__ge__": "py_ge",
    "__str__": "str",
    "__repr__": "py2v_dunder_repr",
    "__len__": "len",
    "__getitem__": "py2v_dunder_getitem",
    "__setitem__": "index_set",
    "__contains__": "py2v_dunder_contains",
    "__neg__": "py_neg",
    "__pos__": "py_pos",
    "__invert__": "py_invert",
}



def _refuse_unsafe_uppercase_overrides(tree):
    # V dispatches an inherited method on the embedded base, not the Python
    # subclass. A newly supported uppercase override can therefore be bypassed.
    classes = {c.name: c for c in tree.body if isinstance(c, ast.ClassDef)}
    unsafe = set()
    for cls in classes.values():
        if len(cls.bases) != 1 or not isinstance(cls.bases[0], ast.Name):
            continue
        base = classes.get(cls.bases[0].id)
        if base is None:
            continue
        own = {f.name for f in cls.body if isinstance(f, ast.FunctionDef)
               and re.search("[A-Z]", f.name)}
        old = {f.name for f in base.body if isinstance(f, ast.FunctionDef)}
        overridden = own & old
        if not overridden:
            continue
        if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
               and n.func.attr in overridden and isinstance(n.func.value, ast.Name)
               and n.func.value.id == "self"
               for method in base.body if isinstance(method, ast.FunctionDef)
               for n in ast.walk(method)):
            unsafe.add(getattr(cls, "_binding", None))
    unsafe.discard(None)
    if not unsafe:
        return
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and getattr(node.func, "_binding", None) in unsafe):
            node._stdlib_operation = "__py2v__.unsafe_uppercase_virtual_override"


def _lower_named_dunder_operations(tree, facts):
    """Call Python's own hooks where V cannot overload the operator.

    V derives !=, <=, > and >= from == and <; Python permits independent
    implementations. Unary operators and floor division also need named methods.
    Only a receiver resolved to a class in this file selects one of these hooks.
    """
    if facts is None:
        return
    classes = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    if not classes:
        return

    def defines(name, method, seen=None):
        seen = set() if seen is None else seen
        cls = classes.get(name)
        if cls is None or name in seen:
            return False
        seen.add(name)
        return (any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and n.name == method for n in cls.body)
                or any(isinstance(b, ast.Name) and defines(b.id, method, seen)
                       for b in cls.bases))

    def call_hook(node, receiver, method, args):
        typ = getattr(receiver, "_assumed", getattr(receiver, "_type", None))
        info = facts.types[typ] if typ is not None else {}
        if info.get("k") != "instance" or not defines(info.get("name"), method):
            return node
        call = ast.Call(func=ast.Attribute(value=receiver, attr=method, ctx=ast.Load()),
                        args=args, keywords=[])
        return ast.copy_location(call, node)

    def methods(cls):
        return {n.name for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

    def overrides(name, method):
        # V runs an inherited method on the base, which calls the base's methods and reads
        # its fields where Python uses those a subclass defines again
        cls = classes.get(name)
        if cls is None or method in methods(cls) or not defines(name, method):
            return False
        chain = []
        while cls is not None and cls not in chain:
            chain.append(cls)
            if not cls.bases:
                break
            if len(cls.bases) != 1 or cls.keywords or not isinstance(cls.bases[0], ast.Name):
                return True
            cls = classes.get(cls.bases[0].id)
            if cls is None and chain[-1].bases[0].id != "object":
                return True
        owner = next((i for i, c in enumerate(chain) if method in methods(c)), None)
        if owner is None:
            return True
        names = [methods(c) | set(_extract_class_declarations(c)) for c in chain]
        above = set().union(*names[owner:])
        return any((own - {"__init__"}) & above for own in names[:owner])

    class Lower(ast.NodeTransformer):
        def visit_Call(self, node):
            self.generic_visit(node)
            # `len(x)` calls the class's `__len__`; V would read a method value `x.len`
            if (isinstance(node.func, ast.Name) and node.func.id == "len"
                    and getattr(node.func, "_binding", None) is None
                    and len(node.args) == 1 and not node.keywords
                    and not isinstance(node.args[0], ast.Starred)):
                typ = getattr(node.args[0], "_assumed", getattr(node.args[0], "_type", None))
                if typ is not None and not overrides(facts.types[typ].get("name"), "__len__"):
                    call = call_hook(node, node.args[0], "__len__", [])
                    if call is not node:
                        call._stdlib_operation = "__py2v__.class_len"
                    return call
            return node

        def visit_UnaryOp(self, node):
            self.generic_visit(node)
            method = {ast.USub: "__neg__", ast.UAdd: "__pos__",
                      ast.Invert: "__invert__"}.get(type(node.op))
            return call_hook(node, node.operand, method, []) if method else node

        def visit_BinOp(self, node):
            self.generic_visit(node)
            if isinstance(node.op, ast.FloorDiv):
                return call_hook(node, node.left, "__floordiv__", [node.right])
            return node

        def visit_Compare(self, node):
            self.generic_visit(node)
            methods = {ast.NotEq: "__ne__", ast.LtE: "__le__", ast.Gt: "__gt__",
                       ast.GtE: "__ge__"}
            if len(node.ops) != 1:
                operands = [node.left] + node.comparators
                for receiver, op in zip(operands, node.ops):
                    method = methods.get(type(op))
                    if method and call_hook(node, receiver, method, []) is not node:
                        # A chain must retain its once-only operands and lazy comparisons.
                        # Do not silently substitute V's derived ordering for Python hooks.
                        labels = ast.List(elts=[ast.Constant(value=type(op).__name__)
                                                for op in node.ops], ctx=ast.Load())
                        call = ast.Call(func=ast.Name(id="py2v_unsupported_comparison_chain",
                                                     ctx=ast.Load()),
                                        args=[labels] + operands, keywords=[])
                        return ast.copy_location(call, node)
                return node
            method = methods.get(type(node.ops[0]))
            return call_hook(node, node.left, method, node.comparators) if method else node

    Lower().visit(tree)


def _dunder_to_v_op(name: str) -> str:
    """Return the V operator/method name for a Python dunder method, or ''."""
    return _DUNDER_V_OP.get(name, "")


# Python names that are renamed on every reference so the emitted V identifier is
# legal. Keys are Python dunder names, values are their V spelling.
_DUNDER_NAME_MAP: Dict[str, str] = {
    "__file__": "file___",
}


def _is_protocol_class(node: ast.ClassDef) -> bool:
    """Return True if the class directly inherits from Protocol."""
    for base in node.bases:
        if isinstance(base, ast.Name) and base.id == "Protocol":
            return True
        if isinstance(base, ast.Attribute) and base.attr == "Protocol":
            return True
    return False


def _extract_generic_type_params(node: ast.ClassDef) -> List[str]:
    """Return list of type parameter names from Generic[T, U, ...] base class."""
    for base in node.bases:
        # Generic[T] or typing.Generic[T]
        if isinstance(base, ast.Subscript):
            name = ""
            if isinstance(base.value, ast.Name):
                name = base.value.id
            elif isinstance(base.value, ast.Attribute):
                name = base.value.attr
            if name == "Generic":
                # slice is either a Name (single) or Tuple (multiple)
                s = base.slice
                if isinstance(s, ast.Name):
                    return [s.id]
                if isinstance(s, ast.Tuple):
                    return [e.id for e in s.elts if isinstance(e, ast.Name)]
    return []


def _is_v_generic_name(name: str) -> bool:
    return len(name) == 1 and "A" <= name <= "Z"


def _shorten_generic_names(tree: ast.Module) -> None:
    """Give long generic parameter names one capital letter each.

    V only accepts a single capital letter as a generic parameter, so
    `class Queue(Generic[QueueType])` cannot become `struct Queue[QueueType]`.
    A name in a `Generic[...]` base that is not one capital letter gets a
    letter that appears nowhere in the module as an identifier. Every
    `ast.Name` of that spelling is renamed, and so is a string annotation that
    is exactly the name.

    A name is left alone when the module also binds the spelling some other
    way (a parameter, a variable, a function, a class, an attribute, two
    imports, ...), since nothing else is rewritten. A module with more names
    than free letters keeps the remaining names as they are.
    """
    long_names: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for name in _extract_generic_type_params(node):
                if not _is_v_generic_name(name) and name not in long_names:
                    long_names.append(name)
    if not long_names:
        return

    # The one binding a type parameter may have: `Name = TypeVar(...)`.
    typevar_targets = set()
    typevar_names = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and isinstance(node.value, ast.Call)
                and isinstance(node.value.func, (ast.Name, ast.Attribute))):
            func = node.value.func
            if (func.id if isinstance(func, ast.Name) else func.attr) == "TypeVar":
                typevar_targets.add(id(node.targets[0]))
                typevar_names.add(node.targets[0].id)

    # Every identifier the tree spells outside a Name being read, and every
    # Name, so a chosen letter is new and a name bound otherwise is known.
    taken = set()
    bound_otherwise = set()
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            taken.add(node.id)
            if not isinstance(node.ctx, ast.Load) and id(node) not in typevar_targets:
                bound_otherwise.add(node.id)
            continue
        if isinstance(node, ast.Constant):
            continue
        for _, value in ast.iter_fields(node):
            for item in value if isinstance(value, list) else [value]:
                if isinstance(item, str):
                    taken.add(item)
                    # An imported type parameter is still only a type parameter,
                    # unless the spelling is imported twice or is also assigned
                    # a TypeVar here.
                    if not isinstance(node, ast.alias):
                        bound_otherwise.add(item)
        if isinstance(node, ast.alias):
            local = (node.asname or node.name).split(".")[0]
            if local in imported or local in typevar_names:
                bound_otherwise.add(local)
            imported.add(local)
            taken.add(local)

    letters = "TUVWXYZABCDEFGHIJKLMNOPQRS"
    renamed: Dict[str, str] = {}
    for name in long_names:
        if name in bound_otherwise:
            continue
        initial = name.lstrip("_")[:1].upper()
        for letter in initial + letters:
            if _is_v_generic_name(letter) and letter not in taken:
                renamed[name] = letter
                taken.add(letter)
                break
    if not renamed:
        return

    def rename_in_strings(part: Optional[ast.AST]) -> None:
        if part is None:
            return
        if isinstance(part, ast.Constant):
            # Only a string that is the name and nothing else: a longer
            # forward reference would need parsing.
            # Python spells identifiers in NFKC; a string keeps what was typed.
            if isinstance(part.value, str):
                spelled = unicodedata.normalize("NFKC", part.value)
                if spelled in renamed:
                    part.value = renamed[spelled]
            return
        if isinstance(part, ast.Subscript) and isinstance(part.value, (ast.Name, ast.Attribute)):
            base = part.value.id if isinstance(part.value, ast.Name) else part.value.attr
            # The strings of Literal[...] are values, and only the first item
            # of Annotated[...] is a type.
            if base == "Literal":
                return
            if base == "Annotated":
                if isinstance(part.slice, ast.Tuple) and part.slice.elts:
                    rename_in_strings(part.slice.elts[0])
                return
        for child in ast.iter_child_nodes(part):
            rename_in_strings(child)

    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in renamed:
            node.id = renamed[node.id]
        elif isinstance(node, ast.arg):
            rename_in_strings(node.annotation)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            rename_in_strings(node.returns)
        elif isinstance(node, ast.AnnAssign):
            rename_in_strings(node.annotation)


def _detect_class_methods(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Mark methods and resolve the stable receiver of a concrete type method."""
    def bind_receiver(owner: ast.ClassDef, method: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> None:
        if table is None or len(method.decorator_list) != 1:
            return
        decorator = method.decorator_list[0]
        if not (isinstance(decorator, ast.Name) and decorator.id == "classmethod"
                and getattr(decorator, "_binding", None) is None):
            return
        args = method.args.posonlyargs + method.args.args
        receiver = getattr(args[0], "_binding", None) if args else None
        owner_binding = getattr(owner, "_binding", None)
        if receiver is None or owner_binding is None or table.bindings[owner_binding].rebound:
            return
        if table.bindings[receiver].rebound or table.bindings[receiver].captured:
            return
        for part in ast.walk(method):
            qualifier = part.func if isinstance(part, ast.Call) else (
                part.value if isinstance(part, ast.Attribute) else None)
            if isinstance(qualifier, ast.Name) and getattr(qualifier, "_binding", None) == receiver:
                qualifier.id = owner.name
                qualifier._binding = owner_binding

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    item._is_class_method = True
                    item._class_name = node.name
                    bind_receiver(node, item)



# Python bookkeeping class attributes. They describe the class itself and never
# become struct fields; the V backend filters them too, but keeping them out of
# the JSON makes the declarations readable.
_dunder_class_attrs = frozenset({
    "__slots__", "__doc__", "__module__", "__qualname__", "__dict__",
    "__weakref__", "__annotations__", "__dataclass_fields__",
})


def _class_field_types(tree: ast.AST, slots: Dict[str, ast.expr]
                       ) -> Dict[str, Dict[str, str]]:
    """Collect declarations and the types established by an initializer.

    The latter are needed before allocating the empty value passed to init.
    Only classes with a written, non-forwarding initializer acquire new field
    types. In particular, classes without an initializer keep their old layout.
    """
    result: Dict[str, Dict[str, str]] = {}
    classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    methods = {
        node.name: {method.name: _annotation_to_str(method.returns)
                    for method in node.body
                    if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for node in classes
    }
    for node in classes:
        declarations = _extract_class_declarations(node, slots)
        result[node.name] = {n: t for n, t in declarations.items() if t}
    # A local class may be declared after the initializer that constructs it.
    # This only adds known types; cycles without a known type stay unresolved.
    for _ in range(len(classes) + 1):
        changed = False
        for node in classes:
            declarations = _extract_class_declarations(node, slots)
            inferred = _initializer_field_types(node, declarations, result, methods)
            node._initializer_field_types = inferred
            known = {name: typ for name, typ in declarations.items() if typ}
            known.update(inferred)
            if result[node.name] != known:
                result[node.name] = known
                changed = True
        if not changed:
            break
    return result


def _forwarding_initializer(method: ast.FunctionDef) -> bool:
    """Recognize the old field-order path whose printed values must not change."""
    parameters = list(method.args.posonlyargs) + list(method.args.args)
    if (not parameters or parameters[0].arg != "self"
            or method.args.vararg or method.args.kwarg or method.args.kwonlyargs):
        return False
    assigned: List[str] = []
    for stmt in method.body:
        if isinstance(stmt, ast.Pass):
            continue
        if (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant)
                and isinstance(stmt.value.value, str)):
            continue
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            target, value = stmt.targets[0], stmt.value
        elif isinstance(stmt, ast.AnnAssign):
            target, value = stmt.target, stmt.value
        else:
            return False
        if (not isinstance(target, ast.Attribute)
                or not isinstance(target.value, ast.Name)
                or target.value.id != "self" or not isinstance(value, ast.Name)
                or target.attr != value.id):
            return False
        assigned.append(target.attr)
    return assigned == [arg.arg for arg in parameters[1:]]


def _initializer_field_types(node: ast.ClassDef, declarations: Dict[str, str],
                             classes: Dict[str, Dict[str, str]],
                             methods: Dict[str, Dict[str, str]]) -> Dict[str, str]:
    """Infer only fields written by init, without guessing an unknown value type.

    Explicit field annotations win. All assignments to an inferred field must
    agree; an unknown or conflicting assignment leaves that field unresolved.
    Forwarding initializers retain their old field types, including Any, so an
    existing successful program keeps the same observable representation.
    """
    initializer = next((method for method in reversed(node.body)
                        if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and method.name == "__init__"), None)
    if initializer is None or _forwarding_initializer(initializer):
        node._unresolved_init_fields = []
        return {}
    fields = dict(_inherited_field_types(node.name, classes,
                                        [b.id for b in node.bases if isinstance(b, ast.Name)]))
    fields.update(classes.get(node.name, {}))
    candidates: Dict[str, Set[str]] = {}
    local_types = {arg.arg: _annotation_to_str(arg.annotation) or fields.get(arg.arg, "")
                   for arg in _all_args(initializer.args)}
    local_types["self"] = node.name

    def canonical(typ: str) -> str:
        return {"string": "str", "f64": "float"}.get(typ, typ)

    def value_type(value: Optional[ast.AST], local: Dict[str, str]) -> str:
        if isinstance(value, ast.Constant):
            return _infer_type_from_value(value)
        if isinstance(value, ast.Name):
            return canonical(local.get(value.id, ""))
        if isinstance(value, ast.Attribute):
            owner = value_type(value.value, local)
            owner_fields = fields if owner == node.name else classes.get(owner, {})
            return canonical(owner_fields.get(value.attr, ""))
        if isinstance(value, ast.Call):
            if isinstance(value.func, ast.Name) and value.func.id in classes:
                return value.func.id
            if isinstance(value.func, ast.Attribute):
                owner = value_type(value.func.value, local)
                typ = methods.get(owner, {}).get(value.func.attr, "")
                return canonical(typ) if typ not in ("None", "Any") else ""
        if isinstance(value, ast.BinOp):
            left, right = value_type(value.left, local), value_type(value.right, local)
            if (left in ("int", "float") and right in ("int", "float")
                    and isinstance(value.op, (ast.Add, ast.Sub, ast.Mult, ast.Div,
                                              ast.FloorDiv, ast.Mod))):
                return "float" if "float" in (left, right) or isinstance(value.op, ast.Div) else "int"
            if left == right == "str" and isinstance(value.op, ast.Add):
                return "str"
        if isinstance(value, ast.UnaryOp):
            if isinstance(value.op, ast.Not):
                return "bool"
            typ = value_type(value.operand, local)
            if typ in ("int", "float") and isinstance(value.op, (ast.UAdd, ast.USub)):
                return typ
        if isinstance(value, ast.Compare):
            return "bool"
        if isinstance(value, ast.IfExp):
            left, right = value_type(value.body, local), value_type(value.orelse, local)
            return left if left == right else ""
        return ""

    def scan(body: List[ast.stmt], local: Dict[str, str]) -> Dict[str, str]:
        for stmt in body:
            target, typ = None, ""
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                target, typ = stmt.targets[0], value_type(stmt.value, local)
            elif isinstance(stmt, ast.AnnAssign):
                target, typ = stmt.target, _annotation_to_str(stmt.annotation)
            if isinstance(target, ast.Name):
                local[target.id] = typ
            elif (isinstance(target, ast.Attribute)
                  and isinstance(target.value, ast.Name) and target.value.id == "self"):
                candidates.setdefault(target.attr, set()).add(canonical(typ))
                if typ and not declarations.get(target.attr):
                    fields[target.attr] = typ
            elif isinstance(stmt, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                # Branch-local values cannot supply a type after the branch
                # unless every path agrees. Field assignments are collected
                # from every path, including exception handlers.
                branches = [scan(stmt.body, dict(local))]
                if hasattr(stmt, "orelse"):
                    branches.append(scan(stmt.orelse, dict(local)))
                if isinstance(stmt, ast.Try):
                    branches.extend(scan(handler.body, dict(local)) for handler in stmt.handlers)
                    branches.append(scan(stmt.finalbody, dict(local)))
                for name in set().union(*(set(branch) for branch in branches)):
                    types = {branch.get(name, "") for branch in branches}
                    local[name] = types.pop() if len(types) == 1 else ""
        return local

    scan(initializer.body, local_types)
    inferred = {name: next(iter(types)) for name, types in candidates.items()
                if not declarations.get(name) and len(types) == 1 and "" not in types
                and "Any" not in types}
    init_fields = dict(_self_attribute_targets(initializer.body))
    node._unresolved_init_fields = [name for name in init_fields
                                    if not declarations.get(name) and name not in inferred
                                    and name not in getattr(node, "_held_fields", ())]
    return inferred


def _inherited_field_types(class_name: str, known: Dict[str, Dict[str, str]],
                           bases: List[str]) -> Dict[str, str]:
    """Field types a subclass inherits, nearest base first.

    A subclass constructor usually delegates straight to `super().__init__(...)`,
    so the parameters it accepts are the base's fields even though the subclass
    declares none of its own.
    """
    collected: Dict[str, str] = {}
    for base in bases:
        base_fields = known.get(base)
        if base_fields is None:
            continue
        for name, type_name in base_fields.items():
            collected.setdefault(name, type_name)
    return collected


def _all_args(arguments: ast.arguments) -> List[ast.arg]:
    """Every declared parameter, including positional-only and keyword-only."""
    collected: List[ast.arg] = []
    collected.extend(getattr(arguments, "posonlyargs", []) or [])
    collected.extend(arguments.args)
    collected.extend(arguments.kwonlyargs)
    return collected


def _collect_slots_by_class(tree: ast.AST) -> Dict[str, ast.expr]:
    """Map each class name in a module to its `__slots__` expression."""
    slots: Dict[str, ast.expr] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        for item in node.body:
            if (isinstance(item, ast.Assign)
                    and len(item.targets) == 1
                    and isinstance(item.targets[0], ast.Name)
                    and item.targets[0].id == "__slots__"):
                slots[node.name] = item.value
    return slots


def _const_string_sequence(node: ast.expr,
                           slots: Dict[str, ast.expr]) -> Optional[List[str]]:
    """Fold a `__slots__` expression into the attribute names it lists.

    Slots are usually a literal tuple, but they are routinely assembled from a
    base class, so concatenation and a bare name that refers to another class's
    slots are folded too. Anything that needs real evaluation returns None,
    which simply means the class falls back to the other field sources.
    """
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, (ast.Tuple, ast.List)):
        names: List[str] = []
        for element in node.elts:
            folded = _const_string_sequence(element, slots)
            if folded is None:
                return None
            names.extend(folded)
        return names
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _const_string_sequence(node.left, slots)
        right = _const_string_sequence(node.right, slots)
        if left is None or right is None:
            return None
        return left + right
    if isinstance(node, ast.Name):
        referenced = slots.get(node.id)
        if referenced is None:
            return None
        return _const_string_sequence(referenced, slots)
    return None


def _self_attribute_targets(body: List[ast.stmt]) -> List[Tuple[str, str]]:
    """Collect `self.x` assignments in a method body, with a type hint if any.

    Python lets a method assign to any attribute at any point, including inside
    a branch, so the whole body is walked rather than only its top level.
    """
    found: List[Tuple[str, str]] = []
    for node in ast.walk(ast.Module(body=list(body), type_ignores=[])):
        target = None
        annotation = None
        if isinstance(node, ast.AnnAssign):
            target = node.target
            annotation = _annotation_to_str(node.annotation)
        elif isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
        if (target is None
                or not isinstance(target, ast.Attribute)
                or not isinstance(target.value, ast.Name)
                or target.value.id != "self"):
            continue
        found.append((target.attr, annotation or ""))
    return found


def _extract_class_declarations(node: ast.ClassDef,
                                slots: Optional[Dict[str, ast.expr]] = None
                                ) -> Dict[str, str]:
    """Extract field declarations from a class body.

    Fields come from four places, in the order a V struct should declare them:
    annotated and plain class-level names, the `__slots__` tuple, and `self.x`
    assignments. Every method is searched for the latter, not just `__init__`,
    because plenty of classes only ever assign an attribute from a helper or a
    lifecycle method, and those fields still have to exist in the struct.
    """
    decls: Dict[str, str] = {}
    slots = slots or {}

    def declare(name: str, type_name: str) -> None:
        if not name or name in _dunder_class_attrs:
            return
        if name not in decls:
            decls[name] = type_name
        elif not decls[name] and type_name:
            # A name first seen in `__slots__` is untyped there; the annotated
            # assignment that fills it later carries the real type.
            decls[name] = type_name

    for item in node.body:
        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            declare(item.target.id, _annotation_to_str(item.annotation))
    for item in node.body:
        # Class-level bare assignment: FIELD = value
        if (isinstance(item, ast.Assign)
                and len(item.targets) == 1
                and isinstance(item.targets[0], ast.Name)
                and item.targets[0].id != "__slots__"):
            declare(item.targets[0].id, _infer_type_from_value(item.value))

    declared_slots = slots.get(node.name)
    if declared_slots is not None:
        for slot_name in _const_string_sequence(declared_slots, slots) or []:
            declare(slot_name, "")

    # `__init__` first, so that the fields it establishes lead the struct, then
    # every other method in declaration order.
    methods = [item for item in node.body
               if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for method in methods:
        if method.name != "__init__":
            continue
        for name, type_name in _self_attribute_targets(method.body):
            declare(name, type_name)
    for method in methods:
        if method.name == "__init__":
            continue
        for name, type_name in _self_attribute_targets(method.body):
            declare(name, type_name)
    return decls


def _qualify_class_constant_reads(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> bool:
    """Write `self.ROWS` as `Grid.ROWS`, the module constant the backend declares for a class
    constant whose name V rejects as a field, where the two are one value: `self` is the
    first parameter of a plain method of `Grid` or of a class of the file below it, never
    rebound; `Grid` is bound once in the file, which has no star import; `ROWS` is
    assigned once in the body of `Grid` and in no other class, not to a lambda, and
    nothing stores or deletes an attribute of that name, calls it or sets attributes by
    name. Returns whether the tree changed."""
    if table is None or any(scope.has_star_import for scope in table.scopes):
        return False
    counts: Dict[str, int] = {}
    for binding in table.bindings:
        counts[binding.name] = counts.get(binding.name, 0) + 1
    nodes = list(ast.walk(tree))
    all_classes = {n.name: n for n in nodes if isinstance(n, ast.ClassDef)}
    slot_targets = set()
    for cls in all_classes.values():
        for stmt in cls.body:
            if not (isinstance(stmt, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "__slots__"
                            for t in stmt.targets)):
                continue
            values = (stmt.value.elts if isinstance(stmt.value, (ast.Tuple, ast.List))
                      else [stmt.value])
            if any(not isinstance(v, ast.Constant) or not isinstance(v.value, str)
                   for v in values):
                return False  # dynamic slots could shadow any class constant
            seen = set()
            owner = cls
            while owner is not None and owner.name not in seen:
                seen.add(owner.name)
                slot_targets.update((owner.name, v.value) for v in values)
                owner = (all_classes.get(owner.bases[0].id)
                         if len(owner.bases) == 1 and isinstance(owner.bases[0], ast.Name)
                         else None)
    if any(isinstance(n, ast.Name) and n.id in ("setattr", "delattr", "vars")
           or isinstance(n, ast.Attribute) and n.attr in ("__dict__", "__setattr__")
           or isinstance(n, ast.FunctionDef) and n.name == "__getattribute__" for n in nodes):
        return False
    written = {n.attr for n in nodes
               if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load)}
    written |= {n.func.attr for n in nodes
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    owners: Dict[str, List[ast.ClassDef]] = {}
    for cls in (n for n in nodes if isinstance(n, ast.ClassDef)):
        for item in cls.body:
            targets = (item.targets if isinstance(item, ast.Assign) else [item.target]
                       if isinstance(item, (ast.AnnAssign, ast.AugAssign)) else [])
            names = [t.id for t in targets if isinstance(t, ast.Name)]
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                names.append(item.name)
            for name in names:
                owners.setdefault(name, []).append(cls)
    top = {c.name: c for c in tree.body if isinstance(c, ast.ClassDef)}
    classes = {name: c for name, c in top.items()
               if counts.get(name) == 1 and not c.keywords and not c.decorator_list
               and all(isinstance(b, ast.Name) and (b.id in top or b.id == "object"
                                                     and "object" not in counts)
                       for b in c.bases)}
    constants = set()
    for c in classes.values():
        for s in c.body:
            name = s.targets[0].id if (isinstance(s, ast.Assign) and len(s.targets) == 1
                                       and isinstance(s.targets[0], ast.Name)) else ""
            # a function or another object read through `self` may be bound to it
            if (re.search("[A-Z]", name) and len(owners[name]) == 1
                    and name not in written and (c.name, name) not in slot_targets
                    and not isinstance(s.value, (ast.Name, ast.Attribute))
                    and not any(isinstance(v, (ast.Call, ast.Lambda)) for v in ast.walk(s.value))):
                constants.add((c.name, name))
    methods = {id(f): c for c in classes.values() for f in c.body
               if isinstance(f, ast.FunctionDef) and not f.decorator_list
               and (f.args.posonlyargs + f.args.args)[:1]}

    def defining(cls: ast.ClassDef, name: str) -> Optional[ast.ClassDef]:
        seen = set()
        while cls is not None and cls.name not in seen:
            seen.add(cls.name)
            if (cls.name, name) in constants:
                return cls
            bases = [classes.get(b.id) for b in cls.bases if isinstance(b, ast.Name) and b.id != "object"]
            cls = bases[0] if len(bases) == 1 else None
        return None

    changed = False
    for node in nodes:
        if not (isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load)
                and isinstance(node.value, ast.Name)
                and (bid := getattr(node.value, "_binding", None)) is not None):
            continue
        binding = table.bindings[bid]
        method = table.scopes[binding.scope]._node
        cls = methods.get(id(method))
        if (cls is None or not binding.is_param or binding.rebound
                or (method.args.posonlyargs + method.args.args)[0].arg != binding.name):
            continue
        if (cls.name, node.attr) in slot_targets and node.attr in owners:
            # A subclass slot descriptor can shadow the base's constant.
            node._api = "__py2v__.slot_shadowed_class_constant"
            changed = True
            continue
        owner = defining(cls, node.attr)
        if owner is not None:
            node.value = ast.copy_location(ast.Name(id=owner.name, ctx=ast.Load()), node.value)
            changed = True
    return changed


def _attribute_names(tree: ast.Module, slots: Dict[str, ast.expr]) -> List[str]:
    """Every name the file may use as an attribute: the backend gives a field or method
    whose name V rejects a V name that is none of these (`field_spellings`). Keywords
    count, since a constructor keyword names a field, and so do literal names given
    to `getattr`, `setattr`, `hasattr` and `delattr`."""
    names: Set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            names.add(node.attr)
        elif isinstance(node, ast.keyword) and node.arg:
            names.add(node.arg)
        elif isinstance(node, ast.ClassDef):
            names.update(_extract_class_declarations(node, slots))
            names.update(s.name for s in node.body
                         if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)))
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
              and node.func.id in ("getattr", "setattr", "hasattr", "delattr")
              and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)
              and isinstance(node.args[1].value, str)):
            names.add(node.args[1].value)
    return sorted(names)


def _extract_class_defaults(node: ast.ClassDef, mutable_vars, redefined,
                            ctx: Optional["AnalysisContext"] = None) -> Dict[str, Any]:
    """Extract default values for class-level fields."""
    if ctx is None:
        ctx = AnalysisContext.empty()
    defaults = {}
    for item in node.body:
        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            if item.value is not None:
                defaults[item.target.id] = _node_to_dict(item.value, mutable_vars, redefined, ctx)
        elif isinstance(item, ast.Assign):
            if (len(item.targets) == 1
                    and isinstance(item.targets[0], ast.Name)):
                defaults[item.targets[0].id] = _node_to_dict(item.value, mutable_vars, redefined, ctx)
    return defaults


def _scalar_tuple_text(types: list, top: dict, fallback: str = "") -> str:
    """Recognize homogeneous tuples, optionally in a list or as dict values."""
    if fallback and top["k"] in ("unknown", "never"):
        return fallback
    prefix = ""
    if top["k"] == "list":
        prefix, top = "list_", types[top["elem"]]
    elif top["k"] == "dict" and types[top["key"]]["k"] in ("str", "int", "bool"):
        prefix, top = "dict_", types[top["value"]]
    alternatives = [types[i] for i in top["members"]] if top["k"] == "union" else [top]
    kinds = set()
    for entry in alternatives:
        if entry["k"] == "tuple":
            kinds.update(types[i]["k"] for i in entry["elems"])
        elif entry["k"] == "tuple_of":
            kinds.add(types[entry["elem"]]["k"])
        else:
            return ""
    if kinds in ({"str"}, {"float"}):
        return prefix + "tuple_" + next(iter(kinds))
    if fallback.startswith(prefix + "tuple_") and kinds <= {
            fallback.removeprefix(prefix + "tuple_"), "unknown", "never"}:
        return fallback
    return ""


def _mark_tuple_properties(tree: ast.Module, facts: Any) -> None:
    """A read of a local property in a scalar tuple calls the corresponding V getter."""
    if facts is None:
        return
    properties = {(cls._binding, fn.name)
                  for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)
                  for fn in cls.body if isinstance(fn, ast.FunctionDef)
                  and len(fn.decorator_list) == 1
                  and isinstance((dec := fn.decorator_list[0]), ast.Name)
                  and dec.id == "property" and getattr(dec, "_binding", None) is None}
    context = AnalysisContext(facts=facts)
    types = facts.types
    marked = set()
    for node in ast.walk(tree):
        if (not isinstance(node, ast.Tuple) or not isinstance(node.ctx, ast.Load)
                or context.bool_text(node) not in ("tuple_float", "tuple_str")):
            continue
        for item in node.elts:
            if isinstance(item, ast.Attribute) and not getattr(item, "_api", ""):
                owner = getattr(item.value, "_represented", None)
                if (owner is not None and types[owner]["k"] == "instance"
                        and (types[owner]["class_binding"], item.attr) in properties):
                    item._api = "__py2v__.tuple_property"
                    marked.add((types[owner]["class_binding"], item.attr))

    # Once a tuple display needs a property getter, use it for other reads of
    # that same property too: a bare print must not show its V function value.
    for item in ast.walk(tree):
        if not (isinstance(item, ast.Attribute) and isinstance(item.ctx, ast.Load)
                and not getattr(item, "_api", "")):
            continue
        owner = getattr(item.value, "_represented", None)
        if (owner is not None and types[owner]["k"] == "instance"
                and (types[owner]["class_binding"], item.attr) in marked):
            item._api = "__py2v__.tuple_property"


def _mark_empty_tuple_text(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Type an empty display only where every use is a Python text conversion."""
    if table is None or any(scope.has_star_import for scope in table.scopes):
        return
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    reads: Dict[int, list] = collections.defaultdict(list)

    def shown(node: ast.expr) -> bool:
        parent = parents.get(node)
        if isinstance(parent, ast.FormattedValue):
            return parent.value is node and (parent.format_spec is None or not parent.format_spec.values)
        if isinstance(parent, ast.Tuple):
            enclosing = parents.get(parent)
            if (isinstance(enclosing, ast.BinOp) and enclosing.right is parent
                    and isinstance(enclosing.op, ast.Mod) and isinstance(enclosing.left, ast.Constant)
                    and isinstance(enclosing.left.value, str)):
                parts = re.split(r"(%[%sr])", enclosing.left.value)
                return (sum(p in ("%s", "%r") for p in parts[1::2]) == len(parent.elts)
                        and all("%" not in p for p in parts[::2]))
        if not isinstance(parent, ast.Call) or node not in parent.args:
            return False
        if (isinstance(parent.func, ast.Attribute) and parent.func.attr == "format"
                and isinstance(parent.func.value, ast.Constant)
                and parent.func.value.value == "{}"):
            return parent.args == [node] and not parent.keywords
        return (isinstance(parent.func, ast.Name) and parent.func.id in ("print", "str", "repr")
                and getattr(parent.func, "_binding", None) is None)

    for node in parents:
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            reads[getattr(node, "_binding", None)].append(node)
    for node, parent in parents.items():
        literal = isinstance(node, ast.Tuple) and not node.elts and isinstance(node.ctx, ast.Load)
        constructor = (isinstance(node, ast.Call) and not node.args and not node.keywords
                       and string_sites.builtin(node.func, "tuple"))
        if not (literal or constructor):
            continue
        if shown(node):
            node._empty_tuple_text = True
        elif isinstance(parent, ast.Assign) and len(parent.targets) == 1 and parent.value is node:
            name = parent.targets[0]
            binding = getattr(name, "_binding", None)
            if (isinstance(name, ast.Name) and binding is not None
                    and len(table.bindings[binding].sites) == 1
                    and reads[binding] and all(shown(use) for use in reads[binding])):
                for use in [node, *reads[binding]]:
                    use._empty_tuple_text = True


def _plan_tuple_text_formats(tree: ast.Module, facts: Any) -> None:
    """Resolve literal format fields before V can reorder or repeat their arguments."""
    if facts is None:
        return
    context = AnalysisContext(facts=facts)

    def plan(node, kind, args, parts):
        call = ast.Call(func=ast.Name(id="py2v_" + kind, ctx=ast.Load()), keywords=[],
                        args=args + [ast.List(elts=[ast.Constant(value=p) for p in parts],
                                              ctx=ast.Load())])
        call._api = "__py2v__." + kind
        call._runtime_annotation = "string"
        node._tuple_text_call = ast.fix_missing_locations(ast.copy_location(call, node))

    for node in ast.walk(tree):
        if (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod)
                and isinstance(node.left, ast.Constant) and isinstance(node.left.value, str)
                and isinstance(node.right, ast.Name)):
            value = node.right
            tag = context.bool_text(value)
            type_id = getattr(value, "_type", None)
            if tag not in ("tuple_float", "tuple_str") or type_id is None:
                continue
            typ = facts.types[type_id]
            fields = re.split(r"(%[%sr])", node.left.value)
            count = sum(part in ("%s", "%r") for part in fields[1::2])
            if (typ["k"] == "tuple" and count == len(typ["elems"]) and count
                    and all("%" not in part for part in fields[::2])):
                plan(node, "tuple_percent", [value], fields)
            continue
        if not isinstance(node, ast.Call):
            continue
        if hasattr(node, "_format_positional"):
            start = 1 + node._format_positional
            template = node.args[0]
            positional = node.args[1:start]
            keys = node.args[start::2]
            if not all(isinstance(k, ast.Constant) and k.value != "**" for k in keys):
                continue
            named = [(k.value, v) for k, v in zip(keys, node.args[start + 1::2])]
        elif (isinstance(node.func, ast.Attribute) and node.func.attr == "format"):
            template = node.func.value
            positional = node.args
            named = [(kw.arg, kw.value) for kw in node.keywords]
        else:
            continue
        if (not isinstance(template, ast.Constant) or not isinstance(template.value, str)
                or any(k is None for k, _ in named)
                or any(isinstance(a, ast.Starred) for a in positional)):
            continue
        args = positional + [v for _, v in named]
        tags = [context.bool_text(a) for a in args]
        if (not any("tuple_" in tag for tag in tags)
                or any(isinstance(a, ast.Call) and tag.startswith("tuple_")
                       for a, tag in zip(args, tags))):
            continue
        names = {k: i + len(positional) for i, (k, _) in enumerate(named)}
        automatic = 0
        numbered = False
        parts = []
        try:
            for literal, field, spec, conversion in Formatter().parse(template.value):
                parts.append(literal)
                if field is None:
                    continue
                if field == "":
                    if numbered or automatic >= len(positional):
                        break
                    index = automatic
                    automatic += 1
                elif re.fullmatch(r"[0-9]{1,8}", field):
                    numbered = True
                    index = int(field)
                    if automatic or index >= len(positional):
                        break
                elif field in names:
                    index = names[field]
                else:
                    break
                if spec or conversion not in (None, "s", "r"):
                    break
                if "tuple_" not in tags[index] and (
                        conversion is not None or _flat_kind(args[index], facts)
                        not in ("bool", "int", "float", "str")):
                    break
                parts.append(index)
            else:
                indices = [i for i in parts if isinstance(i, int)]
                node._tuple_format_result = True
                if indices != list(range(len(args))) or hasattr(node, "_format_positional"):
                    plan(node, "tuple_brace_format", args, parts)
        except ValueError:
            pass


def _mark_tuple_text_results(tree: ast.Module, table: Any, facts: Any) -> None:
    """Keep Python string quoting when the text of a tuple is itself a container item."""
    if table is None or facts is None or table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    context = AnalysisContext(facts=facts)
    evidence = string_sites.StringSites(nodes, table)

    def origin(node):
        key = evidence.alias_origin(node)
        if key is None:
            return node
        values = evidence.assignments.get(key, ())
        return values[0] if len(values) == 1 else node

    def rendered(node, visiting=frozenset()):
        node = origin(node)
        if getattr(node, "_tuple_text_call", None) or getattr(node, "_tuple_format_result", False):
            return True
        if isinstance(node, ast.JoinedStr):
            return any(isinstance(p, ast.FormattedValue) and "tuple_" in context.bool_text(p.value)
                       for p in node.values)
        if not isinstance(node, ast.Call) or node in visiting:
            return False
        if (not node.keywords and len(node.args) == 1
                and any(string_sites.builtin(node.func, name) for name in ("str", "repr"))):
            return "tuple_" in context.bool_text(node.args[0])
        fn = evidence.functions.get(string_sites.binding(node.func))
        return bool(fn and len(fn.body) == 1 and isinstance(fn.body[0], ast.Return)
                    and rendered(fn.body[0].value, visiting | {node}))

    for node in nodes:
        source = origin(node)
        if isinstance(source, ast.List):
            values = source.elts
            shape = "list_tuple_result"
        elif (isinstance(source, ast.Dict) and all(k is not None
                and _flat_kind(k, facts) in ("str", "int", "bool") for k in source.keys)):
            values = source.values
            shape = "dict_tuple_result"
        else:
            continue
        converted = [rendered(value) for value in values]
        if any(converted) and all(done or _flat_kind(value, facts) == "str"
                                  for value, done in zip(values, converted)):
            node._tuple_result_text = shape


def _declared_bool_text(annotation: str) -> str:
    """AnalysisContext.bool_text for a value declared as the type `annotation` names."""
    aliases = {"List": "list", "Dict": "dict", "Tuple": "tuple", "Set": "set"}
    words = [aliases.get(word, word) for word in re.split(r"[\[\], ]+", annotation) if word]
    if words and words[0] == "tuple":
        items = set(words[1:]) - {"Ellipsis"}
        if items in ({"str"}, {"float"}):
            return "tuple_" + next(iter(items))
    if "bool" not in words:
        return ""
    if words[0] in ("list", "dict") and set(words) <= {"list", "dict", "bool", "int", "str"}:
        return "list_str" if "str" in words else "list"
    if words[0] == "tuple" and set(words[1:]) <= {"bool", "Ellipsis"}:
        return "tuple"
    return "set" if words == ["set", "bool"] else ""


def _annotation_to_str(node: Optional[ast.AST]) -> str:
    if node is None:
        return ""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Constant):
        return str(node.value)
    if isinstance(node, ast.Subscript):
        return f"{_annotation_to_str(node.value)}[{_annotation_to_str(node.slice)}]"
    if isinstance(node, ast.Attribute):
        return f"{_annotation_to_str(node.value)}.{node.attr}"
    if isinstance(node, ast.Tuple):
        return ", ".join(_annotation_to_str(e) for e in node.elts)
    if isinstance(node, ast.List):
        return "[" + ", ".join(_annotation_to_str(e) for e in node.elts) + "]"
    # PEP 604: X | Y union types (Python 3.10+)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        left = _annotation_to_str(node.left)
        right = _annotation_to_str(node.right)
        # X | None  ->  Optional[X]
        if right == "None":
            return f"Optional[{left}]"
        # None | X  ->  Optional[X]
        if left == "None":
            return f"Optional[{right}]"
        # General union: X | Y  ->  just use left for now
        return left
    return ""


def _unparse_expr(node: ast.AST) -> str:
    """Render annotation-like syntax on Python 3.8, which lacks ast.unparse."""
    unparse = getattr(ast, "unparse", None)
    if unparse is not None:
        return unparse(node)
    if isinstance(node, ast.Index):
        return _unparse_expr(node.value)
    if isinstance(node, ast.Subscript):
        return f"{_unparse_expr(node.value)}[{_unparse_expr(node.slice)}]"
    if isinstance(node, ast.Tuple):
        return ", ".join(_unparse_expr(e) for e in node.elts)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        return f"{_unparse_expr(node.left)} | {_unparse_expr(node.right)}"
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return repr(node.value)
    return _annotation_to_str(node)


# ---------------------------------------------------------------------------
# AST to JSON serializer
# ---------------------------------------------------------------------------

def _node_to_dict(node: ast.AST, mutable_vars: Set[str],
                  redefined: Dict[int, List[str]],
                  ctx: Optional[AnalysisContext] = None) -> Dict[str, Any]:
    """Convert an AST node to a JSON-serializable dict.

    ``ctx`` carries per-file annotation maps (var_annotations and
    func_ret_annotations).  It is never None inside a call – callers that
    do not have a context yet should pass ``AnalysisContext.empty()``.
    """
    if ctx is None:
        ctx = AnalysisContext.empty()
    if planned := getattr(node, "_tuple_text_call", None):
        return _node_to_dict(planned, mutable_vars, redefined, ctx)
    if (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub)
            and isinstance(node.operand, ast.Constant) and type(node.operand.value) is int
            and node.operand.value >= 2**63):
        # Python parses the sign separately, including for the signed minimum.
        node = ast.copy_location(ast.Constant(value=-node.operand.value), node)
    if (isinstance(node, ast.Constant) and isinstance(node.value, str)
            and any(0xD800 <= ord(ch) <= 0xDFFF for ch in node.value)):
        # The JSON parser combines a surrogate pair into one Unicode scalar;
        # Python retains two code points. A lone surrogate is not valid UTF-8.
        reason = ast.copy_location(ast.Constant(
            value=f"line {node.lineno}: Python surrogate text cannot be represented as V UTF-8"), node)
        func = ast.copy_location(ast.Name(id="unsupported_unicode_surrogate", ctx=ast.Load()), node)
        call = ast.copy_location(ast.Call(func=func, args=[reason], keywords=[]), node)
        call._api = "__py2v__.unsupported_unicode_surrogate"
        node = call
    # Convenience aliases used throughout this function
    var_annotations = ctx.var_annotations
    result: Dict[str, Any] = {}
    result["node_type"] = type(node).__name__
    refusal = getattr(node, '_list_identity_error', '')
    if refusal and isinstance(node, ast.Lambda):
        result['list_identity_error'] = refusal

    # Location info
    for attr in ("lineno", "col_offset", "end_lineno", "end_col_offset"):
        if hasattr(node, attr):
            val = getattr(node, attr)
            if val is not None:
                result[attr] = val

    # Scalar aliases written as assignments share the existing type-alias representation.
    if getattr(node, "_native_type_alias", ""):
        target = node.target if isinstance(node, ast.AnnAssign) else node.targets[0]
        result["node_type"] = "TypeAlias"
        result["name"] = _node_to_dict(target, mutable_vars, redefined, ctx)
        result["value"] = _node_to_dict(
            _annotation_node(node._native_type_alias, node), mutable_vars, redefined, ctx)

    # Handle specific node types
    elif isinstance(node, ast.Module):
        result['list_identity_module_errors'] = [
            item._list_identity_error for item in ast.walk(node)
            if getattr(item, '_list_identity_error', '')
            and not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))]
        result["condition_walrus_names"] = getattr(node, "_condition_walrus_names", [])
        result["module_consts"] = getattr(node, "_module_consts", [])
        result["attribute_names"] = _attribute_names(node, ctx.slots_by_class)
        result["rebound_functions"] = list(getattr(node, "_rebound_functions", {}).items())
        result["body"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.body]
        docstring = _extract_docstring(node)
        if docstring:
            result["docstring_comment"] = docstring

    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        scheduling_refusal = getattr(node, "_scheduling_refusal", "")
        result["name"] = node.name
        result["is_nested"] = getattr(node, "_is_nested", False)
        result["is_recursive"] = getattr(node, "_is_recursive", False)
        result["capture_names"] = getattr(node, "_capture_names", [])
        result["capture_mutable"] = getattr(node, "_capture_mutable", [])
        # json2.Any treats a dictionary key named `_type` as a discriminator.
        # Python binding names are data, so encode them as record values.
        result["capture_types"] = [
            {"name": name, "annotation": annotation}
            for name, annotation in sorted(getattr(node, "_capture_types", {}).items())
        ]
        result["capture_refusal"] = getattr(node, "_capture_refusal", "")
        # A refused body has no conditions left to assign these names.
        result["condition_walrus_names"] = ([] if refusal or scheduling_refusal
                                             else getattr(node, "_condition_walrus_names", []))

        # Compute mutable vars within this function FIRST
        tracker = ScopeTracker()
        tracker.visit(node)
        func_mutable = (tracker.mutable | ctx.rebound_parameters(node)
                        | set(getattr(node, "_captured_mutable", [])))
        result["mutable_vars"] = sorted(func_mutable)

        # Build a local var_annotation map including parameter annotations so
        # Name nodes inside the function body can get v_annotation hints.
        # A name this function binds itself is not the module variable of the same name.
        owned = ctx.owned_names(node)
        local_ann = {k: v for k, v in var_annotations.items() if k not in owned}
        # Positional and keyword args
        for a in list(node.args.posonlyargs) + list(node.args.args) + list(node.args.kwonlyargs):
            if a.annotation is not None and isinstance(a, ast.arg):
                name = a.arg
                ann_str = _annotation_to_str(a.annotation)
                if ann_str == 'str':
                    ann_str = 'string'
                local_ann[name] = ann_str
        # vararg/kwarg
        if node.args.vararg is not None:
            va = node.args.vararg
            if va.annotation is not None:
                ann_str = _annotation_to_str(va.annotation)
                if ann_str == 'str':
                    ann_str = 'string'
                local_ann[va.arg] = ann_str
        if node.args.kwarg is not None:
            ka = node.args.kwarg
            if ka.annotation is not None:
                ann_str = _annotation_to_str(ka.annotation)
                if ann_str == 'str':
                    ann_str = 'string'
                local_ann[ka.arg] = ann_str

        # Collect simple annotated assignments and simple constant assignments
        # at the top-level of the function body (conservative). This lets
        # local variables with obvious types provide v_annotation hints to
        # Name nodes inside the function body.
        for stmt in node.body:
            if isinstance(stmt, ast.AnnAssign):
                if isinstance(stmt.target, ast.Name) and stmt.annotation is not None:
                    tgt = stmt.target.id
                    tstr = _annotation_to_str(stmt.annotation)
                    if tstr == 'str':
                        tstr = 'string'
                    if tstr:
                        local_ann[tgt] = tstr
            elif isinstance(stmt, ast.Assign):
                # Simple assignment of constant literal: x = 1
                if len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                    tgt = stmt.targets[0].id
                    typ = _infer_type_from_value(stmt.value)
                    if typ == 'str':
                        local_ann[tgt] = 'string'
                    elif typ != '':
                        local_ann[tgt] = typ

        for name, typ in getattr(node, "_condition_walrus_hints", {}).items():
            # This local shadows a module name just as a plain assignment does.
            # The planner excludes parameters and every other local binding.
            local_ann[name] = _normalize_inferred_type_name(typ)

        # `def __init__(self, x): self.x = x` against an annotated field gives
        # the parameter the field's type. Without it the field is typed but the
        # assignment that fills it is not, which V rejects.
        for arg in _all_args(node.args):
            if arg.annotation is not None or arg.arg == "self":
                continue
            field_type = ctx.field_types.get(arg.arg)
            if field_type and field_type not in ("", "Any"):
                local_ann[arg.arg] = field_type

        # Serialised after local_ann so an inferred parameter type can ride along.
        result["args"] = _arguments_to_dict(node.args, func_mutable, local_ann)

        if scheduling_refusal:
            site = f"{node._scheduling_file}:{node.lineno}"
            panic = ast.Call(func=ast.Name(id="panic", ctx=ast.Load()),
                             args=[ast.Constant(value=scheduling_refusal), ast.Constant(value=site)],
                             keywords=[])
            panic._api = "__py2v__.coroutine_refusal"
            result["body"] = [_node_to_dict(ast.Expr(value=panic), func_mutable, redefined, ctx)]
            # The backend's class emitter consumes ordinary function definitions.
            result["node_type"] = "FunctionDef"
        elif refusal:
            result["body"] = [{'node_type': 'Pass', 'list_identity_error': refusal}]
        else:
            body_ctx = AnalysisContext(local_ann, ctx.func_ret_annotations, ctx.slots_by_class,
                                       ctx.field_types, table=ctx.table, facts=ctx.facts)
            result["body"] = [_node_to_dict(n, func_mutable, redefined, body_ctx) for n in node.body]
            guards = ctx.int_defaults(node)
            for stmt, emitted in zip(node.body, result["body"]):
                if stmt in guards:
                    emitted["int_default"] = guards[stmt]
        result["decorator_list"] = [_node_to_dict(d, mutable_vars, redefined, ctx) for d in node.decorator_list]
        result["returns"] = _node_to_dict(node.returns, mutable_vars, redefined, ctx) if node.returns else None
        result["type_comment"] = getattr(node, "type_comment", None)
        result["is_void"] = _is_void_function(node)
        if getattr(node, "_raises", False):
            result["raises"] = True
        result["is_generator"] = _is_generator(node)
        result["is_class_method"] = getattr(node, "_is_class_method", False)
        result["class_name"] = getattr(node, "_class_name", "")
        result["decorator_kind"] = _detect_decorator_kind(node.decorator_list)
        result["dunder_op"] = getattr(node, "_overload_name", _dunder_to_v_op(node.name))
        inferred_ret = _infer_return_type(node)
        if inferred_ret:
            result["v_annotation"] = inferred_ret

    elif isinstance(node, ast.ClassDef):
        declarations = _extract_class_declarations(node, ctx.slots_by_class)
        declarations.update(getattr(node, "_initializer_field_types", {}))
        own_types = {name: typ for name, typ in declarations.items() if typ}
        base_names = [b.id for b in node.bases if isinstance(b, ast.Name)]
        field_types = dict(_inherited_field_types(node.name, ctx.class_field_types,
                                                  base_names))
        field_types.update(own_types)
        body_ctx = AnalysisContext(ctx.var_annotations, ctx.func_ret_annotations,
                                   ctx.slots_by_class, field_types, table=ctx.table, facts=ctx.facts)
        result["name"] = node.name
        result["bases"] = [_node_to_dict(b, mutable_vars, redefined, ctx) for b in node.bases]
        result["keywords"] = [_keyword_to_dict(kw, mutable_vars, redefined, ctx) for kw in node.keywords]
        result["body"] = [_node_to_dict(n, mutable_vars, redefined, body_ctx) for n in node.body]
        result["decorator_list"] = [_node_to_dict(d, mutable_vars, redefined, ctx) for d in node.decorator_list]
        # Lists of [name, value] pairs, not objects keyed by the field name: V's json2 reads a
        # "_type" key as a sum type tag, so a field named `_type` would make the file undecodable.
        result["declarations"] = [[name, typ] for name, typ in declarations.items()]
        result["field_bool_text"] = [[name, shape] for name, typ in declarations.items()
                                     if (shape := _declared_bool_text(typ))]
        result["class_defaults"] = [
            [name, default] for name, default
            in _extract_class_defaults(node, mutable_vars, redefined, ctx).items()]
        result["unresolved_init_fields"] = getattr(node, "_unresolved_init_fields", [])
        result["is_protocol"] = _is_protocol_class(node)
        result["type_params"] = _extract_generic_type_params(node)
        result["repr_text"] = getattr(node, "_repr_text", False)
        text_name, text_fields = getattr(node, "_text_fields", ("", []))
        result["text_fields"] = text_fields if text_name == node.name else []
        result["text_open_floats"] = getattr(node, "_text_open_floats", []) if result["text_fields"] else []
        # Extract class-level docstring
        if (node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)):
            result["docstring_comment"] = node.body[0].value.value

    elif isinstance(node, ast.Return):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx) if node.value else None

    elif isinstance(node, ast.Delete):
        result["targets"] = [_node_to_dict(t, mutable_vars, redefined, ctx) for t in node.targets]

    elif isinstance(node, ast.Assign):
        result["targets"] = [_node_to_dict(t, mutable_vars, redefined, ctx) for t in node.targets]
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)
        result["type_comment"] = getattr(node, "type_comment", None)
        redef = redefined.get(id(node), [])
        if redef:
            result["redefined_targets"] = redef
        # Mark TypeVar assignments so the backend can skip them
        if (isinstance(node.value, ast.Call)
                and isinstance(node.value.func, (ast.Name, ast.Attribute))):
            fname = (node.value.func.id if isinstance(node.value.func, ast.Name)
                     else node.value.func.attr)
            if fname == "TypeVar":
                result["is_typevar_assign"] = True
        # Literal[...] subscript type aliases are pure type-system metadata.
        if (isinstance(node.value, ast.Subscript)
                and isinstance(node.value.value, (ast.Name, ast.Attribute))):
            sname = (node.value.value.id if isinstance(node.value.value, ast.Name)
                     else node.value.value.attr)
            if sname == "Literal":
                result["is_typevar_assign"] = True
                # Extract the literal values so the backend can emit a const block.
                slice_node = node.value.slice
                raw_elts = []
                if isinstance(slice_node, ast.Tuple):
                    raw_elts = slice_node.elts
                else:
                    raw_elts = [slice_node]
                lit_values = []
                for elt in raw_elts:
                    if isinstance(elt, ast.Constant):
                        lit_values.append(elt.value)
                if lit_values:
                    result["literal_values"] = lit_values
                    # name is the first target identifier
                    if node.targets and isinstance(node.targets[0], ast.Name):
                        result["literal_name"] = node.targets[0].id

    elif isinstance(node, ast.AugAssign):
        result["target"] = _node_to_dict(node.target, mutable_vars, redefined, ctx)
        result["op"] = {"node_type": type(node.op).__name__}
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)

    elif isinstance(node, ast.AnnAssign):
        native_map = ctx.native_map_annotation(node)
        annotation = _annotation_node(native_map, node.annotation) if native_map else node.annotation
        if native_map:
            ctx.var_annotations[node.target.id] = native_map
        result["target"] = _node_to_dict(node.target, mutable_vars, redefined, ctx)
        result["annotation"] = _node_to_dict(annotation, mutable_vars, redefined, ctx)
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx) if node.value else None
        result["simple"] = node.simple

    elif isinstance(node, (ast.For, ast.AsyncFor)):
        result["target"] = _node_to_dict(node.target, mutable_vars, redefined, ctx)
        # A loop name with a single binding site and no captures can only be
        # assigned by range itself. Its mutable flag also counts loop iteration.
        if (isinstance(node, ast.For) and isinstance(node.target, ast.Name)
                and isinstance(node.iter, ast.Call) and isinstance(node.iter.func, ast.Name)
                and node.iter.func.id == "range" and getattr(node.iter.func, "_binding", None) is None
                and ctx.table is not None):
            target_binding = getattr(node.target, "_binding", None)
            if target_binding is not None:
                info = ctx.table.bindings[target_binding]
                if (info.scope != 0 and not info.captured and not info.declared_global
                        and not info.declared_nonlocal and len(info.sites) == 1):
                    result["target"]["api"] = "__py2v__.range_induction"
        result["iter"] = _node_to_dict(node.iter, mutable_vars, redefined, ctx)
        result["body"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.body]
        result["orelse"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.orelse]
        result["type_comment"] = getattr(node, "type_comment", None)
        result["level"] = getattr(node, "_level", 0)

    elif isinstance(node, ast.While):
        result["test"] = _node_to_dict(node.test, mutable_vars, redefined, ctx)
        result["body"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.body]
        result["orelse"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.orelse]
        result["level"] = getattr(node, "_level", 0)

    elif isinstance(node, ast.If):
        result["lower_condition_walrus"] = getattr(node, "_lower_condition_walrus", False)
        result["test"] = _node_to_dict(node.test, mutable_vars, redefined, ctx)
        result["body"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.body]
        result["orelse"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.orelse]
        result["level"] = getattr(node, "_level", 0)

    elif isinstance(node, (ast.With, ast.AsyncWith)):
        result["items"] = [_withitem_to_dict(item, mutable_vars, redefined, ctx) for item in node.items]
        result["body"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.body]
        result["type_comment"] = getattr(node, "type_comment", None)

    elif isinstance(node, ast.Raise):
        result["exc"] = _node_to_dict(node.exc, mutable_vars, redefined, ctx) if node.exc else None
        result["cause"] = _node_to_dict(node.cause, mutable_vars, redefined, ctx) if node.cause else None
        if getattr(node, "_mode", ""):
            result["mode"] = node._mode
            result["guard"] = getattr(node, "_guard", 0)
            result["bases"] = getattr(node, "_bases", None) or []

    elif hasattr(ast, "TryStar") and isinstance(node, ast.TryStar):
        result["body"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.body]
        result["handlers"] = [_handler_to_dict(h, mutable_vars, redefined, ctx) for h in node.handlers]
        result["orelse"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.orelse]
        result["finalbody"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.finalbody]

    elif isinstance(node, ast.Try):
        result["body"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.body]
        result["handlers"] = [_handler_to_dict(h, mutable_vars, redefined, ctx) for h in node.handlers]
        result["orelse"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.orelse]
        result["finalbody"] = [_node_to_dict(n, mutable_vars, redefined, ctx) for n in node.finalbody]
        if getattr(node, "_guard", 0):
            result["guard"] = node._guard

    elif isinstance(node, ast.Assert):
        result["test"] = _node_to_dict(node.test, mutable_vars, redefined, ctx)
        result["msg"] = _node_to_dict(node.msg, mutable_vars, redefined, ctx) if node.msg else None

    elif isinstance(node, ast.Import):
        result["names"] = [_alias_to_dict(a) for a in node.names]

    elif isinstance(node, ast.ImportFrom):
        result["module"] = node.module
        result["names"] = [_alias_to_dict(a) for a in node.names]
        result["level"] = node.level

    elif isinstance(node, ast.Global):
        result["names"] = node.names

    elif isinstance(node, ast.Nonlocal):
        result["names"] = node.names

    elif hasattr(ast, "TypeAlias") and isinstance(node, ast.TypeAlias):
        result["name"] = _node_to_dict(node.name, mutable_vars, redefined, ctx)
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)

    elif hasattr(ast, "Match") and isinstance(node, ast.Match):
        result["subject"] = _node_to_dict(node.subject, mutable_vars, redefined, ctx)
        result["cases"] = [
            _match_case_to_dict(c, mutable_vars, redefined, ctx) for c in node.cases
        ]

    elif isinstance(node, ast.Expr):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)

    # Expressions
    elif isinstance(node, ast.BoolOp):
        result["op"] = {"node_type": type(node.op).__name__}
        result["values"] = [_node_to_dict(v, mutable_vars, redefined, ctx) for v in node.values]

    elif isinstance(node, ast.NamedExpr):
        result["target"] = _node_to_dict(node.target, mutable_vars, redefined, ctx)
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)
        result["hoist"] = getattr(node, "_hoist", False)

    elif isinstance(node, ast.BinOp):
        result["left"] = _node_to_dict(node.left, mutable_vars, redefined, ctx)
        result["op"] = {"node_type": type(node.op).__name__}
        result["right"] = _node_to_dict(node.right, mutable_vars, redefined, ctx)
        # `[] + xs` has the items of xs: an empty display adds none and has no item type
        lists = [part for part in (node.left, node.right)
                 if not (isinstance(part, ast.List) and not part.elts)]
        if isinstance(node.op, ast.Add) and (items := ctx.list_items(lists)):
            result["list_items"] = items

    elif isinstance(node, ast.UnaryOp):
        result["op"] = {"node_type": type(node.op).__name__}
        result["operand"] = _node_to_dict(node.operand, mutable_vars, redefined, ctx)

    elif isinstance(node, ast.Lambda):
        result["args"] = _arguments_to_dict(node.args, mutable_vars)
        result["body"] = _node_to_dict(node.body, mutable_vars, redefined, ctx)
        # Attempt to infer simple return type for lambda bodies (constants/straightforward
        # expressions) and mark lambdas as inlinable when the body is a single simple
        # expression. This helps the backend emit typed closures and inline bodies.
        try:
            ret_type = _infer_type_from_value(node.body)
        except Exception:
            ret_type = ""
        if ret_type:
            result["v_annotation"] = ret_type
        # Mark simple lambda bodies as inlinable so backends can prefer AST-level
        # inlining instead of fragile textual substitution.
        if isinstance(node.body, (ast.Constant, ast.Name, ast.Attribute,
                                  ast.Call, ast.BinOp, ast.Subscript)):
            result["inlinable"] = True
            # Provide a source fallback when available (Python 3.9+ ast.unparse)
            if hasattr(ast, "unparse"):
                try:
                    result["body_src"] = _unparse_expr(node.body)
                except Exception:
                    pass

    elif isinstance(node, ast.IfExp):
        result["test"] = _node_to_dict(node.test, mutable_vars, redefined, ctx)
        result["body"] = _node_to_dict(node.body, mutable_vars, redefined, ctx)
        result["orelse"] = _node_to_dict(node.orelse, mutable_vars, redefined, ctx)

    elif isinstance(node, ast.Dict):
        result["keys"] = [_node_to_dict(k, mutable_vars, redefined, ctx) if k else None for k in node.keys]
        result["values"] = [_node_to_dict(v, mutable_vars, redefined, ctx) for v in node.values]

    elif isinstance(node, ast.Set):
        result["elts"] = [_node_to_dict(e, mutable_vars, redefined, ctx) for e in node.elts]

    elif isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
        result["elt"] = _node_to_dict(node.elt, mutable_vars, redefined, ctx)
        result["generators"] = [_comprehension_to_dict(g, mutable_vars, redefined, ctx) for g in node.generators]

    elif isinstance(node, ast.DictComp):
        result["key"] = _node_to_dict(node.key, mutable_vars, redefined, ctx)
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)
        result["generators"] = [_comprehension_to_dict(g, mutable_vars, redefined, ctx) for g in node.generators]

    elif isinstance(node, ast.Await):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)

    elif isinstance(node, ast.Yield):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx) if node.value else None
        result["used_as_value"] = getattr(node, "_used_as_value", False)

    elif isinstance(node, ast.YieldFrom):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)
        result["used_as_value"] = getattr(node, "_used_as_value", False)

    elif isinstance(node, ast.Compare):
        result["left"] = _node_to_dict(node.left, mutable_vars, redefined, ctx)
        result["ops"] = [{"node_type": type(op).__name__} for op in node.ops]
        result["comparators"] = [_node_to_dict(c, mutable_vars, redefined, ctx) for c in node.comparators]
        if getattr(node, "_truth_test", False):
            result["truth_test"] = True
        if getattr(node, "_same_object", False):
            result["same_object"] = True

    elif isinstance(node, ast.Call):
        result["func"] = _node_to_dict(node.func, mutable_vars, redefined, ctx)
        result["args"] = [_node_to_dict(a, mutable_vars, redefined, ctx) for a in node.args]
        result["keywords"] = [_keyword_to_dict(kw, mutable_vars, redefined, ctx) for kw in node.keywords]
        if getattr(node, "_subject_class", ""):
            result["subject_class"] = node._subject_class
        if getattr(node, "_isinstance_dynamic_types", False):
            result["isinstance_dynamic_types"] = True
        if nominal := getattr(node, "_isinstance_nominal", ""):
            result["isinstance_nominal"] = nominal
        if getattr(node, "_api", ""):
            result["api"] = node._api
        elif items := ctx.set_items(node):
            result["api"] = "__py2v__.set_of:" + items
        if operation := getattr(node, "_stdlib_operation", ""):
            result["api"] = operation
        if getattr(node, "_propagate", False):
            result["propagate"] = True
        callee = getattr(node, "_callee", None)
        if callee is not None and callee.returns is not None:
            result["callee_returns"] = _node_to_dict(callee.returns, mutable_vars, {}, ctx)
        if getattr(node, "_guard", 0):
            result["guard"] = node._guard
        # Attach v_annotation for calls when the callee is a top-level function
        # with an explicit return annotation discovered during pre-scan.
        if isinstance(node.func, ast.Name):
            fname = node.func.id
            if fname in ctx.func_ret_annotations:
                result["v_annotation"] = ctx.func_ret_annotations[fname]

    elif isinstance(node, ast.FormattedValue):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)
        result["conversion"] = node.conversion
        result["format_spec"] = _node_to_dict(node.format_spec, mutable_vars, redefined, ctx) if node.format_spec else None
        if nested_format := getattr(node, "_nested_format", ""):
            result["nested_format"] = nested_format

    elif isinstance(node, ast.JoinedStr):
        result["values"] = [_node_to_dict(v, mutable_vars, redefined, ctx) for v in node.values]

    elif isinstance(node, ast.Constant):
        result["value"] = _constant_value(node.value)
        result["kind"] = node.kind
        if type(node.value) is int and not -2**63 <= node.value < 2**64:
            result["value"] = str(node.value)
            result["kind"] = "py2v_large_int"
        # Provide v_annotation for primitive literal types to help downstream
        # type-aware transpilation in the backend.
        if isinstance(node.value, bool):
            result["v_annotation"] = "bool"
        elif isinstance(node.value, int):
            result["v_annotation"] = "int"
            if not -2**31 <= node.value < 2**31 and result["kind"] != "py2v_large_int":
                result["value"] = {"node_type": "int", "decimal": str(node.value)}
        elif isinstance(node.value, float):
            # An explicit empty annotation also blocks inferred fallback below.
            result["v_annotation"] = ("" if getattr(node, "_integral_float_rebound", False)
                                      else "float")
        elif isinstance(node.value, str):
            result["v_annotation"] = "string"
        elif isinstance(node.value, bytes):
            # Represent raw bytes literals as a bytes annotation; backend may map
            # this to a V `[]u8` literal.
            result["v_annotation"] = "bytes"

    elif isinstance(node, ast.Attribute):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)
        result["attr"] = node.attr
        result["bound_append"] = getattr(node, "_bound_append", "")
        result["ctx"] = {"node_type": type(node.ctx).__name__}
        if getattr(node, "_api", ""):
            result["api"] = node._api

    elif isinstance(node, ast.Subscript):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)
        result["slice"] = _node_to_dict(node.slice, mutable_vars, redefined, ctx)
        result["ctx"] = {"node_type": type(node.ctx).__name__}
        if hasattr(node, "_key_read"):
            route = -1 if hasattr(node, "_propagate") else getattr(node, "_guard", 0)
            if route or not hasattr(node, "_exposed"):  # else a handler waits: keep V's read
                result.update(key_read=node._key_read, route=route)

    elif isinstance(node, ast.Starred):
        result["value"] = _node_to_dict(node.value, mutable_vars, redefined, ctx)
        result["ctx"] = {"node_type": type(node.ctx).__name__}

    elif isinstance(node, ast.Name):
        # Python module dunders with a direct V spelling are renamed here so
        # that every reference site agrees. A read of `__file__` is V's `@FILE`,
        # the path of the source file as a compile-time string.
        if node.id == "__file__" and isinstance(node.ctx, ast.Load):
            result["id"] = "@FILE"
        else:
            result["id"] = _DUNDER_NAME_MAP.get(node.id, node.id)
        result["ctx"] = {"node_type": type(node.ctx).__name__}
        result["is_mutable"] = node.id in mutable_vars
        if getattr(node, "_math_member", ""):
            result["math_member"] = node._math_member
        if getattr(node, "_api", ""):
            result["api"] = node._api
        # Attach simple v_annotation if we discovered one during pre-scan
        if node.id in var_annotations:
            result["v_annotation"] = var_annotations[node.id]

    elif isinstance(node, (ast.List, ast.Tuple)):
        # Native V lists cannot preserve a separate float tag for an integral
        # float beside ints. Do not turn formerly integral native lists into
        # f64 lists until the mixed-element representation can preserve tags.
        if (isinstance(node, ast.List) and node.elts
                and not getattr(node, "_numeric_sum_display", False)
                and all(isinstance(e, ast.Constant)
                        and (type(e.value) is int or type(e.value) is float
                             and e.value.is_integer() and -(1 << 31) <= e.value < (1 << 31))
                        for e in node.elts)
                and any(type(e.value) is int for e in node.elts)):
            for element in node.elts:
                if type(element.value) is float:
                    element._integral_float_rebound = True
        result["elts"] = [_node_to_dict(e, mutable_vars, redefined, ctx) for e in node.elts]
        result["ctx"] = {"node_type": type(node.ctx).__name__}
        starred = [e.value for e in node.elts if isinstance(e, ast.Starred)]
        if (isinstance(node, ast.List) and isinstance(node.ctx, ast.Load) and starred
                and (items := ctx.list_items(starred, [e for e in node.elts
                                                       if not isinstance(e, ast.Starred)]))):
            result["list_items"] = items

    elif isinstance(node, ast.Slice):
        result["lower"] = _node_to_dict(node.lower, mutable_vars, redefined, ctx) if node.lower else None
        result["upper"] = _node_to_dict(node.upper, mutable_vars, redefined, ctx) if node.upper else None
        result["step"] = _node_to_dict(node.step, mutable_vars, redefined, ctx) if node.step else None

    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        fields = (ctx.field_types if node.value.id == "self" else
                  ctx.class_field_types.get(var_annotations.get(node.value.id, ""), {}))
        field_type = fields.get(node.attr, "")
        if "u64" in field_type:
            result["v_annotation"] = field_type

    # The backend reads `v_annotation` on an expression as its type. Where the passes above
    # did not set one, the inferred scalar type fills it in.
    if isinstance(node, ast.expr) and "v_annotation" not in result:
        scalar = getattr(node, "_runtime_annotation", "") or ctx.scalar_annotation(node)
        if scalar:
            result["v_annotation"] = scalar

    if isinstance(node, ast.expr) and getattr(node, "_runtime_annotation", ""):
        result["v_annotation"] = node._runtime_annotation
    if isinstance(node, ast.Name) and getattr(node, "_bound_generator_sum", False):
        result["v_annotation"] = "py2v_bound_generator"
    if isinstance(node, ast.Name) and getattr(node, "_native_unsigned_constant", False):
        result["v_annotation"] = "u64"
    if isinstance(node, (ast.Name, ast.Attribute)) and getattr(node, "_class_path", ""):
        result["class_path"] = node._class_path
    if isinstance(node, ast.expr) and (shape := ctx.text_shape(node)):
        result["text_shape"] = shape
    if isinstance(node, ast.expr) and (shape := ctx.bool_text(node)):
        result["bool_text"] = shape
    return result


def _constant_value(value: Any) -> Any:
    """Convert a Python constant to JSON-safe representation."""
    if value is None:
        return None
    if value is True:
        return True
    if value is False:
        return False
    if isinstance(value, (int, float, str)):
        return value
    if isinstance(value, bytes):
        return {"node_type": "bytes", "value": list(value)}
    if value is Ellipsis:
        return {"node_type": "Ellipsis"}
    if isinstance(value, complex):
        return {"node_type": "complex", "real": value.real, "imag": value.imag}
    return str(value)


def _gather_var_annotations(tree: ast.Module) -> Dict[str, str]:
    """Collect simple variable annotations from module-level AnnAssign and
    simple Assign-to-constant statements. Returns a mapping name -> v_annotation
    (e.g., 'x' -> 'int' or 'string'). This is intentionally conservative.
    """
    ann: Dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.AnnAssign):
            # Only consider simple name targets
            if isinstance(node.target, ast.Name) and node.annotation is not None:
                ann_name = node.target.id
                type_str = _annotation_to_str(node.annotation)
                if type_str:
                    # Normalize basic Python types to the frontend v_annotation
                    if type_str == 'str':
                        ann[ann_name] = 'string'
                    else:
                        ann[ann_name] = type_str
        elif isinstance(node, ast.Assign):
            # Simple assignment of constant literal: x = 1
            if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                tgt = node.targets[0].id
                typ = _infer_type_from_value(node.value)
                if typ == 'str':
                    ann[tgt] = 'string'
                elif typ != '':
                    ann[tgt] = typ
        elif (isinstance(node, ast.If) and isinstance(node.test, ast.NamedExpr)
              and getattr(node.test, "_hoist", False)):
            # A hoisted walrus binds its name like `x = value`.
            typ = _infer_type_from_value(node.test.value)
            if typ == 'str':
                ann[node.test.target.id] = 'string'
            elif typ != '':
                ann[node.test.target.id] = typ
    return ann


def _gather_func_return_annotations(tree: ast.Module) -> Dict[str, str]:
    """Collect explicit return annotations from top-level FunctionDef nodes.
    Returns mapping function_name -> v_annotation (string)
    """
    ret: Dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.returns is not None:
                rt = _annotation_to_str(node.returns)
                if rt == 'str':
                    rt = 'string'
                if rt:
                    ret[node.name] = rt
    return ret


def _arguments_to_dict(args: ast.arguments, mutable_vars: Set[str],
                      hints: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    hints = hints or {}
    return {
        "node_type": "arguments",
        "posonlyargs": [_arg_to_dict(a, mutable_vars, hints) for a in args.posonlyargs],
        "args": [_arg_to_dict(a, mutable_vars, hints) for a in args.args],
        "vararg": _arg_to_dict(args.vararg, mutable_vars, hints) if args.vararg else None,
        "kwonlyargs": [_arg_to_dict(a, mutable_vars, hints) for a in args.kwonlyargs],
        "kw_defaults": [_node_to_dict(d, mutable_vars, {}, AnalysisContext.empty()) if d else None for d in args.kw_defaults],
        "kwarg": _arg_to_dict(args.kwarg, mutable_vars, hints) if args.kwarg else None,
        "defaults": [_node_to_dict(d, mutable_vars, {}, AnalysisContext.empty()) for d in args.defaults],
    }


def _arg_to_dict(arg: ast.arg, mutable_vars: Set[str],
                 hints: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    hints = hints or {}
    result = {
        "node_type": "arg",
        "arg": arg.arg,
        "annotation": _node_to_dict(arg.annotation, mutable_vars, {}, AnalysisContext.empty()) if arg.annotation else None,
        "type_comment": getattr(arg, "type_comment", None),
        "is_mutable": arg.arg in mutable_vars and not getattr(arg, "_local_sequence_rebind", False),
    }
    # An inferred type for a parameter that carries no annotation of its own, so
    # that the declaration and its uses agree on the V type.
    if arg.annotation is None and hints.get(arg.arg):
        result["v_annotation"] = hints[arg.arg]
    for attr in ("lineno", "col_offset", "end_lineno", "end_col_offset"):
        if hasattr(arg, attr):
            val = getattr(arg, attr)
            if val is not None:
                result[attr] = val
    return result


def _keyword_to_dict(kw: ast.keyword, mutable_vars: Set[str],
                     redefined: Dict[int, List[str]],
                     ctx: Optional[AnalysisContext] = None) -> Dict[str, Any]:
    if ctx is None:
        ctx = AnalysisContext.empty()
    result = {
        "node_type": "keyword",
        "arg": kw.arg,
        "value": _node_to_dict(kw.value, mutable_vars, redefined, ctx),
    }
    for attr in ("lineno", "col_offset", "end_lineno", "end_col_offset"):
        if hasattr(kw, attr):
            val = getattr(kw, attr)
            if val is not None:
                result[attr] = val
    return result


def _alias_to_dict(alias: ast.alias) -> Dict[str, Any]:
    result = {
        "node_type": "alias",
        "name": alias.name,
        "asname": alias.asname,
    }
    for attr in ("lineno", "col_offset", "end_lineno", "end_col_offset"):
        if hasattr(alias, attr):
            val = getattr(alias, attr)
            if val is not None:
                result[attr] = val
    return result


def _handler_to_dict(handler: ast.ExceptHandler, mutable_vars: Set[str],
                     redefined: Dict[int, List[str]],
                     ctx: Optional[AnalysisContext] = None) -> Dict[str, Any]:
    if ctx is None:
        ctx = AnalysisContext.empty()
    result = {
        "node_type": "ExceptHandler",
        "type": _node_to_dict(handler.type, mutable_vars, redefined, ctx) if handler.type else None,
        "name": handler.name,
        "body": [_node_to_dict(n, mutable_vars, redefined, ctx) for n in handler.body],
    }
    if getattr(handler, "_classes", None) is not None:
        result["classes"] = handler._classes
    for attr in ("lineno", "col_offset", "end_lineno", "end_col_offset"):
        if hasattr(handler, attr):
            val = getattr(handler, attr)
            if val is not None:
                result[attr] = val
    return result


def _withitem_to_dict(item: ast.withitem, mutable_vars: Set[str],
                      redefined: Dict[int, List[str]],
                      ctx: Optional[AnalysisContext] = None) -> Dict[str, Any]:
    if ctx is None:
        ctx = AnalysisContext.empty()
    return {
        "node_type": "withitem",
        "context_expr": _node_to_dict(item.context_expr, mutable_vars, redefined, ctx),
        "optional_vars": _node_to_dict(item.optional_vars, mutable_vars, redefined, ctx) if item.optional_vars else None,
    }


def _comprehension_to_dict(comp: ast.comprehension, mutable_vars: Set[str],
                           redefined: Dict[int, List[str]],
                           ctx: Optional[AnalysisContext] = None) -> Dict[str, Any]:
    if ctx is None:
        ctx = AnalysisContext.empty()
    return {
        "node_type": "comprehension",
        "target": _node_to_dict(comp.target, mutable_vars, redefined, ctx),
        "iter": _node_to_dict(comp.iter, mutable_vars, redefined, ctx),
        "ifs": [_node_to_dict(i, mutable_vars, redefined, ctx) for i in comp.ifs],
        "is_async": bool(comp.is_async),
        "nested_scope": " ".join(sorted(getattr(comp, "_nested_scope", ()))),
    }


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def _mutating_method_names(tree: ast.Module) -> Set[str]:
    """Names of the methods that change their object: they store into `self` (an attribute,
    an element, a mutating list call) or call such a method on `self`."""
    methods = [fn for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)
               for fn in cls.body if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
               and fn.args.args and fn.args.args[0].arg == "self" and fn.name != "__init__"]
    names: Set[str] = set()
    ScopeTracker.mutating_methods = set()
    while True:
        found = set()
        for fn in methods:
            tracker = ScopeTracker()
            tracker.visit(fn)
            if "self" in tracker.mutable:
                found.add(fn.name)
        if found == names:
            return names
        names = found
        ScopeTracker.mutating_methods = names


def _mutating_function_params(tree: ast.Module,
                              table: Optional[symbols.SymbolTable]) -> Dict[str, Set[int]]:
    """For each function outside a class: the positions of the parameters the backend
    declares `mut`, which are those the body changes, except a rebound number, string or
    bool (copied inside the function). Calls between such functions carry the fact on."""
    class_level = {id(fn) for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)
                   for fn in cls.body}
    functions = [fn for fn in ast.walk(tree)
                 if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and id(fn) not in class_level]
    ctx = AnalysisContext(table=table)
    found: Dict[str, Set[int]] = {}
    ScopeTracker.mutating_functions = {}
    while True:
        current: Dict[str, Set[int]] = {}
        for fn in functions:
            tracker = ScopeTracker()
            tracker.visit(fn)
            changed = tracker.mutable | ctx.rebound_parameters(fn)
            for index, arg in enumerate(fn.args.args):
                value_type = (isinstance(arg.annotation, ast.Name)
                              and arg.annotation.id in ("int", "float", "str", "bool"))
                if (arg.arg in changed and not value_type
                        and not getattr(arg, "_local_sequence_rebind", False)):
                    current.setdefault(fn.name, set()).add(index)
        if current == found:
            return found
        found = current
        ScopeTracker.mutating_functions = found


def _mark_bound_generator_sums(tree: ast.Module) -> None:
    nodes = list(ast.walk(tree))
    bindings: set[int] = set()
    aliases: list[tuple[int, int]] = []
    for node in nodes:
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for target in targets:
            dest = getattr(target, "_binding", None)
            if not isinstance(target, ast.Name) or dest is None:
                continue
            if isinstance(node.value, ast.GeneratorExp):
                bindings.add(dest)
            elif isinstance(node.value, ast.Name):
                source = getattr(node.value, "_binding", None)
                if source is not None:
                    aliases.append((dest, source))
    while True:
        before = len(bindings)
        bindings.update(dest for dest, source in aliases if source in bindings)
        if len(bindings) == before:
            break
    for node in nodes:
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sum"
                and getattr(node.func, "_binding", None) is None and node.args
                and isinstance(node.args[0], ast.Name)
                and getattr(node.args[0], "_binding", None) in bindings):
            node.args[0]._bound_generator_sum = True


def _mark_float_index_reads(tree: ast.Module, table: symbols.SymbolTable) -> None:
    """Prove that local list copies, rebinds, and indexed writes retain Python floats."""
    if table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    parents = {child: node for node in nodes for child in ast.iter_child_nodes(node)}
    local = {b.id for b in table.bindings if not b.is_param and table.scopes[b.scope].kind == "function"}

    def float_value(value: ast.AST) -> bool:
        if isinstance(value, ast.Constant):
            return type(value.value) is float
        if isinstance(value, ast.UnaryOp) and isinstance(value.op, (ast.UAdd, ast.USub)):
            return float_value(value.operand)
        if isinstance(value, ast.BinOp) and isinstance(value.op, ast.Div):
            return True
        return (isinstance(value, ast.Call) and isinstance(value.func, ast.Name)
                and value.func.id == "float" and getattr(value.func, "_binding", None) is None
                and len(value.args) <= 1 and not value.keywords)

    def copy_call(value: ast.AST) -> bool:
        return (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)
                and value.func.attr == "copy" and not value.args and not value.keywords)

    roots: set[int] = set()
    unsafe: set[int] = set()
    inputs: dict[int, set[int]] = {}
    aliases: dict[int, set[int]] = {}
    readers: list[tuple[int, ast.Subscript]] = []
    for node in nodes:
        if not isinstance(node, ast.Name):
            continue
        binding = getattr(node, "_binding", None)
        if binding not in local:
            continue
        parent = parents.get(node)
        if isinstance(node.ctx, ast.Store):
            if not isinstance(parent, ast.Assign) or parent.targets != [node]:
                unsafe.add(binding)
                continue
            value = parent.value
            if ((isinstance(value, ast.List) and all(map(float_value, value.elts)))
                    or (isinstance(value, ast.ListComp) and float_value(value.elt))):
                roots.add(binding)
            else:
                source = value.func.value if copy_call(value) else value
                origin = getattr(source, "_binding", None)
                if isinstance(source, ast.Name) and origin in local:
                    inputs.setdefault(binding, set()).add(origin)
                    if source is value:
                        aliases.setdefault(origin, set()).add(binding)
                else:
                    unsafe.add(binding)
            continue
        if isinstance(parent, ast.Subscript) and parent.value is node and not isinstance(parent.slice, ast.Slice):
            if isinstance(parent.ctx, ast.Load):
                readers.append((binding, parent))
                continue
            stmt = parents.get(parent)
            if isinstance(stmt, ast.Assign) and stmt.targets == [parent] and float_value(stmt.value):
                continue
        if isinstance(parent, ast.Attribute) and copy_call(parents.get(parent)):
            continue
        if isinstance(parent, ast.Assign) and parent.value is node and len(parent.targets) == 1:
            target = parent.targets[0]
            if isinstance(target, ast.Name) and getattr(target, "_binding", None) in local:
                continue
        if (isinstance(parent, ast.comprehension) and parent.iter is node
                and isinstance(parents.get(parent), (ast.ListComp, ast.GeneratorExp))):
            continue
        unsafe.add(binding)

    proven = roots - unsafe
    while True:
        reachable = proven | {target for target, origins in inputs.items() if origins & proven}
        reachable -= unsafe
        if reachable == proven:
            break
        proven = reachable
    while True:
        verified = {bid for bid in proven if inputs.get(bid, set()) <= proven
                    and aliases.get(bid, set()) <= proven}
        if verified == proven:
            break
        proven = verified
    for binding, read in readers:
        if binding in proven:
            read._runtime_annotation = "py2v_float_element"


def _fold_sum_after_scalar_setter(tree: ast.Module, table: symbols.SymbolTable) -> None:
    """Use a constant global write at an immediately following literal sum."""
    if table.scopes[0].has_star_import:
        return
    setters: dict[int, tuple[int, int]] = {}
    for stmt in tree.body:
        if not isinstance(stmt, ast.FunctionDef) or stmt.decorator_list or len(stmt.body) != 2:
            continue
        args = stmt.args
        if args.posonlyargs or args.args or args.kwonlyargs or args.vararg or args.kwarg:
            continue
        declare, write = stmt.body
        if (not isinstance(declare, ast.Global) or not isinstance(write, ast.Assign)
                or len(write.targets) != 1 or not isinstance(write.targets[0], ast.Name)
                or write.targets[0].id not in declare.names or not isinstance(write.value, ast.Constant)
                or type(write.value.value) is not int):
            continue
        fn = table.binding(0, stmt.name)
        target = getattr(write.targets[0], "_binding", None)
        if fn is not None and len(fn.sites) == 1 and target is not None:
            setters[fn.id] = (target, write.value.value)

    for prior, stmt in zip(tree.body, tree.body[1:]):
        if not (isinstance(prior, ast.Expr) and isinstance(prior.value, ast.Call)
                and isinstance(prior.value.func, ast.Name) and not prior.value.args
                and not prior.value.keywords):
            continue
        setter = setters.get(getattr(prior.value.func, "_binding", None))
        if setter is None or not isinstance(stmt, ast.Expr) or not isinstance(stmt.value, ast.Call):
            continue
        call = stmt.value
        if (not isinstance(call.func, ast.Name) or call.func.id != "print" or call.keywords
                or getattr(call.func, "_binding", None) is not None or len(call.args) != 1):
            continue
        total = call.args[0]
        if (not isinstance(total, ast.Call) or not isinstance(total.func, ast.Name)
                or total.func.id != "sum" or getattr(total.func, "_binding", None) is not None
                or len(total.args) != 1 or total.keywords or not isinstance(total.args[0], ast.List)):
            continue
        items = total.args[0]
        if len(items.elts) == 1 and isinstance(items.elts[0], ast.Name):
            if getattr(items.elts[0], "_binding", None) == setter[0]:
                items.elts[0] = ast.copy_location(ast.Constant(value=setter[1]), items.elts[0])


def _mark_literal_list_semantics(tree: ast.Module) -> None:
    """Retain ASCII and float provenance across known operations on a literal list."""
    nodes = list(ast.walk(tree))
    if any(isinstance(node, ast.ImportFrom) and any(a.name == "*" for a in node.names)
           for node in nodes):
        return

    def builtin(expr: ast.AST, name: str) -> bool:
        return (isinstance(expr, ast.Name) and expr.id == name
                and getattr(expr, "_binding", None) is None)

    def case_key(expr: ast.AST) -> bool:
        return (isinstance(expr, ast.Attribute) and expr.attr in ("lower", "upper")
                and builtin(expr.value, "str"))

    def safe_sort(call: ast.Call) -> bool:
        return all(kw.arg == "reverse" or (kw.arg == "key"
                   and (case_key(kw.value) or builtin(kw.value, "len"))) for kw in call.keywords)

    def ascii_list(expr: ast.AST) -> bool:
        return isinstance(expr, (ast.List, ast.Tuple)) and all(
            isinstance(item, ast.Constant) and isinstance(item.value, str) and item.value.isascii()
            for item in expr.elts)

    def float_value(expr: ast.AST) -> bool:
        if isinstance(expr, ast.Constant):
            return isinstance(expr.value, float)
        if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, (ast.UAdd, ast.USub)):
            return float_value(expr.operand)
        return isinstance(expr, ast.Call) and builtin(expr.func, "float") and not expr.keywords

    def float_list(expr: ast.AST) -> bool:
        return isinstance(expr, (ast.List, ast.Tuple)) and all(map(float_value, expr.elts))

    parents = {child: parent for parent in nodes for child in ast.iter_child_nodes(parent)}
    stores: dict[int, int] = {}
    ascii_candidates: set[int] = set()
    float_candidates: set[int] = set()
    nonempty_candidates: set[int] = set()
    ascii_unsafe: set[int] = set()
    float_unsafe: set[int] = set()
    nonempty_unsafe: set[int] = set()
    for node in nodes:
        if not isinstance(node, ast.Name):
            continue
        binding = getattr(node, "_binding", None)
        if binding is None:
            continue
        parent = parents.get(node)
        if isinstance(node.ctx, ast.Store):
            stores[binding] = stores.get(binding, 0) + 1
            if ((isinstance(parent, ast.Assign) and len(parent.targets) == 1)
                    or isinstance(parent, ast.AnnAssign)):
                if ascii_list(parent.value):
                    ascii_candidates.add(binding)
                if isinstance(parent.value, ast.List) and float_list(parent.value):
                    float_candidates.add(binding)
                if isinstance(parent.value, ast.List) and parent.value.elts:
                    nonempty_candidates.add(binding)
            continue
        read_only = isinstance(parent, ast.Call) and node in parent.args and (
            builtin(parent.func, "print") or builtin(parent.func, "len")
            or (builtin(parent.func, "sorted") and parent.args == [node] and safe_sort(parent)))
        float_write = False
        append_only = False
        if isinstance(parent, ast.Attribute) and parent.value is node:
            call = parents.get(parent)
            if isinstance(call, ast.Call) and call.func is parent:
                read_only = not call.args and parent.attr in ("sort", "reverse") and safe_sort(call)
                if len(call.args) == 1 and not call.keywords:
                    append_only = parent.attr in ("append", "extend")
                    float_write = ((parent.attr == "append" and float_value(call.args[0]))
                                   or (parent.attr == "extend" and float_list(call.args[0])))
        if isinstance(parent, ast.Subscript) and parent.value is node and isinstance(parent.ctx, ast.Store):
            assignment = parents.get(parent)
            float_write = (not isinstance(parent.slice, ast.Slice) and isinstance(assignment, ast.Assign)
                           and assignment.targets == [parent] and float_value(assignment.value))
        if not read_only:
            ascii_unsafe.add(binding)
        if not (read_only or float_write or (isinstance(parent, ast.Call)
                and builtin(parent.func, "sum") and parent.args and parent.args[0] is node)):
            float_unsafe.add(binding)
        if not (read_only or append_only or (isinstance(parent, (ast.For, ast.comprehension))
                                             and parent.iter is node)):
            nonempty_unsafe.add(binding)

    for node in nodes:
        if isinstance(node, (ast.For, ast.comprehension)) and isinstance(node.iter, ast.Name):
            binding = getattr(node.iter, "_binding", None)
            if binding in nonempty_candidates and binding not in nonempty_unsafe and stores[binding] == 1:
                node.iter._runtime_annotation = "py2v_nonempty_list"
        if not isinstance(node, ast.Call):
            continue
        if builtin(node.func, "sum") and node.args and isinstance(node.args[0], ast.Name):
            source = node.args[0]
            binding = getattr(source, "_binding", None)
            if binding in float_candidates and binding not in float_unsafe and stores[binding] == 1:
                source._runtime_annotation = "py2v_float_list"
        if not any(kw.arg == "key" and case_key(kw.value) for kw in node.keywords):
            continue
        if builtin(node.func, "sorted") and len(node.args) == 1:
            source = node.args[0]
        elif isinstance(node.func, ast.Attribute) and node.func.attr == "sort" and not node.args:
            source = node.func.value
        else:
            continue
        binding = getattr(source, "_binding", None)
        if ascii_list(source) or (isinstance(source, ast.Name) and binding in ascii_candidates
                                 and binding not in ascii_unsafe and stores[binding] == 1):
            for kw in node.keywords:
                if kw.arg == "key" and case_key(kw.value):
                    kw.value._runtime_annotation = "py2v_ascii_sort_key"


def _resolve_bindings(tree: ast.Module) -> Optional[symbols.SymbolTable]:
    """Resolve lexical bindings on the final scope structure of the tree. A file the resolver
    cannot handle is translated without binding facts, as before the resolver existed."""
    try:
        return symbols.analyze(tree)
    except Exception as exc:  # pragma: no cover - reported, never fatal
        print(f"py2v: bindings not resolved: {type(exc).__name__}: {exc}", file=sys.stderr)
        return None


def _mark_math_members(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Set `_math_member` on each read of a name bound by a module-level
    `from math import name [as other]` and bound nowhere else: the member's
    name in `math`. The backend spells it as a member of V's math module."""
    if table is None:
        return
    rebound = {b.id for b in table.bindings if b.rebound or b.kind != "import"}
    members: Dict[int, str] = {}
    for statement in tree.body:
        if isinstance(statement, ast.ImportFrom) and statement.module == "math" and statement.level == 0:
            for alias in statement.names:
                binding = getattr(alias, "_binding", None)
                if binding is not None and binding not in rebound:
                    members[binding] = alias.name
        # `from random import name` rides along, spelled `random.name`.
        if isinstance(statement, ast.ImportFrom) and statement.module == "random" and statement.level == 0:
            for alias in statement.names:
                binding = getattr(alias, "_binding", None)
                if binding is not None and binding not in rebound:
                    members[binding] = "random." + alias.name
    if not members:
        return
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            member = members.get(getattr(node, "_binding", None))
            if member:
                node._math_member = member


def _shown_item(types: List[Dict[str, Any]], type_id: int) -> Optional[str]:
    """The annotation of an inferred type known all through, which V shows as Python does: no
    union, None or unknown part, and no tuple, set or bytes, which V shows as a list. No object
    either: V copies one by value into a new array, where Python's new list keeps the reference."""
    entry = types[type_id]
    kind = entry["k"]
    if kind == "list":
        elem = _shown_item(types, entry["elem"])
        return f"list[{elem}]" if elem else None
    if kind == "dict":
        key, value = _shown_item(types, entry["key"]), _shown_item(types, entry["value"])
        return f"dict[{key}, {value}]" if key and value else None
    return kind if kind in ("int", "float", "str", "bool") else None


def _annotation_for_type(types: List[Dict[str, Any]], type_id: int) -> Optional[str]:
    """The Python annotation that spells a fully known inferred type, or None."""
    entry = types[type_id]
    kind = entry["k"]
    if kind in ("int", "float", "str", "bool"):
        return kind
    if kind == "list":
        elem = _annotation_for_type(types, entry["elem"])
        return f"list[{elem}]" if elem else None
    if kind == "dict":
        key = _annotation_for_type(types, entry["key"])
        value = _annotation_for_type(types, entry["value"])
        return f"dict[{key}, {value}]" if key in ("str", "int") and value else None
    return None


def _is_empty_container(node: ast.expr) -> bool:
    if isinstance(node, ast.List):
        return not node.elts
    if isinstance(node, ast.Dict):
        return not node.keys
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id in ("list", "dict") and not node.args and not node.keywords
            and getattr(node.func, "_binding", None) is None)


@dataclass
class ProjectFacts:
    """What the other files of the project export: summaries from `--summaries`, and this
    file's own dotted name among them."""
    externals: Dict[str, Any] = field(default_factory=dict)
    module_name: Optional[str] = None
    is_package: bool = False


def _sibling_summaries(project: Optional[ProjectFacts]):
    if project is None or project.module_name is None:
        return []
    owner = (project.module_name if project.is_package
             else project.module_name.rpartition(".")[0])
    return [summary for name, summary in project.externals.items()
            if name == summary.get("module") and name != project.module_name
            and (name if summary["is_package"] else name.rpartition(".")[0]) == owner]


def _qualify_guard_classes(tree, table, project, siblings):
    """Keep a script-only class distinct from a sibling's exported class."""
    if table is None or not siblings:
        return False
    guard = next((stmt for stmt in tree.body if getattr(stmt, "_main_guard", False)), None)
    if guard is None:
        return False
    sibling_classes = {name for summary in siblings for name in summary["classes"]}
    used = {b.name for b in table.bindings} | sibling_classes
    renamed = {}
    stem = project.module_name.rsplit(".", 1)[-1].encode("utf-8").hex()
    for node in guard.body:
        if not isinstance(node, ast.ClassDef) or node.name not in sibling_classes:
            continue
        binding = table.bindings[node._binding]
        if binding.scope != guard._scope_id or binding.rebound or binding.declared_nonlocal:
            continue
        candidate = f"Py2vGuard{node.name}_{stem}"
        while candidate in used:
            candidate += "_"
        used.add(candidate)
        renamed[binding.id] = candidate
        node.name = candidate
    for node in ast.walk(guard):
        if isinstance(node, ast.Name) and getattr(node, "_binding", None) in renamed:
            node.id = renamed[node._binding]
    return bool(renamed)


def _qualify_nested_functions(tree, table, project, siblings):
    """Keep a hoisted local function apart from definitions with the same name."""
    if table is None:
        return False
    sibling_names = {name for summary in siblings for name in summary.get("local_bindings", ())}
    module_names = {b.name for b in table.bindings if b.scope == 0
                    and any(how != "import" for _, _, how in b.sites)}
    conflicts = module_names | sibling_names
    used = {b.name for b in table.bindings} | sibling_names
    stem = (project.module_name if project and project.module_name else "script").encode().hex()
    renamed = {}
    serial = 0
    for binding in table.bindings:
        if (binding.kind != "function" or table.scopes[binding.scope].kind != "function"
                or binding.rebound or binding.declared_nonlocal
                or binding.name not in conflicts):
            continue
        while True:
            serial += 1
            candidate = f"py2v_nested_{stem}_{serial}_{binding.name}"
            if candidate not in used:
                break
        used.add(candidate)
        renamed[binding.id] = candidate
    if not renamed:
        return False
    for node in ast.walk(tree):
        candidate = renamed.get(getattr(node, "_binding", None)) if isinstance(
            node, (ast.Name, ast.FunctionDef, ast.AsyncFunctionDef)) else None
        if isinstance(node, ast.Name) and candidate:
            node.id = candidate
        elif candidate:
            node.name = candidate
    return True


def _return_branch_definitions(tree, table):
    """Return each selected local function at the end of its own branch."""
    if table is None:
        return False
    changed = False
    for owner in ast.walk(tree):
        if not isinstance(owner, ast.FunctionDef) or len(owner.body) < 2:
            continue
        branch, tail = owner.body[-2:]
        if not (isinstance(branch, ast.If) and isinstance(tail, ast.Return)
                and isinstance(tail.value, ast.Name)):
            continue
        binding = table.binding(owner._scope_id, tail.value.id)
        if binding is None or binding.id != getattr(tail.value, "_binding", None):
            continue
        arms = []
        while True:
            arms.append(branch.body)
            if len(branch.orelse) != 1 or not isinstance(branch.orelse[0], ast.If):
                arms.append(branch.orelse)
                break
            branch = branch.orelse[0]
        definitions = [arm for arm in arms if len(arm) == 1
                       and isinstance(arm[0], ast.FunctionDef)
                       and arm[0]._binding == binding.id]
        if (len(definitions) < 2 or len(binding.sites) != len(definitions)
                or not all(arm in definitions or (len(arm) == 1 and isinstance(arm[0], ast.Raise))
                           for arm in arms)):
            continue
        owner.body.pop()
        for arm in definitions:
            arm.append(copy.deepcopy(tail))
        changed = True
    return changed


def _select_module_branch_functions(tree, table, project, siblings):
    """Bind matching plain functions once, using the branch Python would execute."""
    if table is None:
        return False
    sibling_names = {name for summary in siblings for name in summary.get("local_bindings", ())}
    used = {b.name for b in table.bindings} | sibling_names
    module_name = project.module_name if project is not None else None
    stem = (module_name or "script").encode("utf-8").hex()
    serial = 0

    def fresh() -> str:
        nonlocal serial
        while True:
            serial += 1
            name = f"py2v_branch_{stem}_{serial}"
            if name not in used:
                used.add(name)
                return name

    def plain(fn: ast.stmt) -> bool:
        return (isinstance(fn, ast.FunctionDef) and fn.name not in ("main", "_")
                and not fn.name.startswith("__") and not fn.decorator_list
                and not fn.args.defaults and not any(fn.args.kw_defaults)
                and fn.args.vararg is None and fn.args.kwarg is None
                and not getattr(fn, "type_params", []) and not _is_generator(fn))

    def branch(stmt: ast.If):
        tests = []
        arms = []
        while True:
            tests.append(stmt.test)
            arms.append(stmt.body)
            if len(stmt.orelse) != 1 or not isinstance(stmt.orelse[0], ast.If):
                arms.append(stmt.orelse)
                break
            stmt = stmt.orelse[0]
        if not all(arm and all(plain(fn) for fn in arm) for arm in arms):
            return None
        by_arm = [{fn.name: fn for fn in arm} for arm in arms]
        names = by_arm[0].keys()
        if any(len(arm) != len(names) or items.keys() != names for arm, items in zip(arms, by_arm)):
            return None
        groups = []
        for name in names:
            defs = [items[name] for items in by_arm]
            first = defs[0]
            if name in sibling_names:
                return None
            binding = table.bindings[first._binding]
            if binding.scope != 0 or binding.declared_global or len(binding.sites) != len(defs):
                return None
            signature = (ast.dump(first.args), ast.dump(first.returns or ast.Constant(None)))
            if any((ast.dump(fn.args), ast.dump(fn.returns or ast.Constant(None))) != signature
                   for fn in defs[1:]):
                return None
            groups.append(defs)
        return tests, groups

    def select(tests: List[ast.expr], values: List[ast.expr]) -> ast.expr:
        value = values[-1]
        for test, selected in reversed(list(zip(tests, values))):
            value = ast.IfExp(test=test, body=selected, orelse=value)
        return value

    def choice(name: str, value: ast.expr, origin: ast.AST) -> ast.Assign:
        target = ast.Name(id=name, ctx=ast.Store())
        stmt = ast.Assign(targets=[target], value=value)
        stmt._module_branch_choice = True
        return ast.fix_missing_locations(ast.copy_location(stmt, origin))

    body = []
    changed = False
    # V constants run before main. Leave groups after runtime statements in place.
    for index, stmt in enumerate(tree.body):
        matched = branch(stmt) if isinstance(stmt, ast.If) else None
        if matched is not None:
            tests, groups = matched
            selector = fresh()
            selected = ast.Name(id=selector, ctx=ast.Load())
            if len(tests) == 1:
                selectors = [ast.Constant(True), ast.Constant(False)]
                chosen = [selected]
            else:
                selectors = [ast.Constant(arm) for arm in range(len(tests) + 1)]
                chosen = [ast.Compare(left=copy.deepcopy(selected), ops=[ast.Eq()],
                                      comparators=[ast.Constant(arm)]) for arm in range(len(tests))]
            body.append(choice(selector, select(tests, selectors), stmt))
            for defs in groups:
                name = defs[0].name
                for fn in defs:
                    fn.name = fresh()
                values = [ast.Name(id=fn.name, ctx=ast.Load()) for fn in defs]
                body.extend(defs)
                body.append(choice(name, select(copy.deepcopy(chosen), values), stmt))
            changed = True
            continue
        body.append(stmt)
        if (isinstance(stmt, (ast.Import, ast.ImportFrom)) or plain(stmt)
                or index == 0 and isinstance(stmt, ast.Expr)
                and isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str)):
            continue
        body.extend(tree.body[index + 1:])
        break
    tree.body = body
    # A later def is an assignment to the existing module binding. Keep the
    # implementations at file scope and leave each replacement in its branch.
    originals = {stmt._binding: stmt for stmt in tree.body if plain(stmt)
                 and getattr(stmt, "_binding", None) is not None}
    branches = {}

    def collect(stmts):
        for stmt in stmts:
            if isinstance(stmt, ast.FunctionDef):
                binding_id = getattr(stmt, "_binding", None)
                if binding_id in originals:
                    branches.setdefault(binding_id, []).append(stmt)
            elif isinstance(stmt, ast.If):
                collect(stmt.body)
                collect(stmt.orelse)

    for stmt in tree.body:
        if isinstance(stmt, ast.If):
            collect(stmt.body)
            collect(stmt.orelse)

    rebound = {}
    replacements = {}
    declarations = []
    for binding_id, choices in branches.items():
        first = originals[binding_id]
        binding = table.bindings[binding_id]
        if (first.name in sibling_names or binding.scope != 0 or binding.declared_global
                or len(binding.sites) != 1 + len(choices)
                or not all(how == "def" for _, _, how in binding.sites)):
            continue
        signature = (ast.dump(first.args), ast.dump(first.returns or ast.Constant(None)))
        if any(not plain(fn) or fn.lineno < first.end_lineno
               or (ast.dump(fn.args), ast.dump(fn.returns or ast.Constant(None))) != signature
               for fn in choices):
            continue
        name = first.name
        first.name = fresh()
        rebound[name] = first.name
        for fn in choices:
            fn.name = fresh()
            declarations.append(fn)
            target = ast.Name(id=name, ctx=ast.Store())
            value = ast.Name(id=fn.name, ctx=ast.Load())
            replacements[id(fn)] = ast.fix_missing_locations(ast.copy_location(
                ast.Assign(targets=[target], value=value), fn))

    def replace(stmts):
        for index, stmt in enumerate(stmts):
            if id(stmt) in replacements:
                stmts[index] = replacements[id(stmt)]
            elif isinstance(stmt, ast.If):
                replace(stmt.body)
                replace(stmt.orelse)

    if rebound:
        replace(tree.body)
        tree.body.extend(declarations)
        tree._rebound_functions = rebound
        changed = True
    return changed


def _stable_import_paths(tree: ast.Module, table: symbols.SymbolTable) -> Dict[int, str]:
    """Absolute imports indexed by lexical binding, including imports inside functions."""
    paths: Dict[int, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [(alias, alias.name if alias.asname else alias.name.split(".")[0])
                     for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
            names = [(alias, node.module + "." + alias.name) for alias in node.names]
        else:
            continue
        for alias, path in names:
            binding = getattr(alias, "_binding", None)
            if binding is not None and not table.bindings[binding].rebound:
                paths[binding] = path
    return paths


def _qualified_import(node: ast.AST, paths: Dict[int, str]) -> str:
    if isinstance(node, ast.Name):
        return paths.get(getattr(node, "_binding", -1), "")
    if isinstance(node, ast.Attribute):
        base = _qualified_import(node.value, paths)
        return base + "." + node.attr if base else ""
    return ""


def _mark_math_operations(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Bind new math call lowerings to direct imports with no other writes."""
    if table is None:
        return
    returns = {"ceil": "int", "trunc": "int", "fabs": "float", "isclose": "bool", "pow": "float"}
    imports: Dict[int, List[Tuple[str, Tuple[int, int]]]] = {}
    for owner in [tree, *(n for n in ast.walk(tree) if isinstance(
            n, (ast.FunctionDef, ast.AsyncFunctionDef)))]:
        for stmt in owner.body:
            if isinstance(stmt, ast.Import):
                names = [(a, "math") for a in stmt.names if a.name == "math"]
            elif isinstance(stmt, ast.ImportFrom) and stmt.module == "math" and not stmt.level:
                names = [(a, "math." + a.name) for a in stmt.names if a.name in returns]
            else:
                continue
            for alias, path in names:
                if (binding := getattr(alias, "_binding", None)) is not None:
                    imports.setdefault(binding, []).append((path, (stmt.lineno, stmt.col_offset)))
    paths = {b: entries[0][0] for b, entries in imports.items()
             if len(entries) == len(table.bindings[b].sites)
             and all(path == entries[0][0] for path, _ in entries)}
    # A module that escapes or whose attributes are written may supply a
    # different function even though the import binding itself is stable.
    receivers = {id(n.value) for n in ast.walk(tree)
                 if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load)}
    escaped = any(isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
                  and paths.get(getattr(n, "_binding", None)) == "math" and id(n) not in receivers
                  for n in ast.walk(tree))
    handlers = any(isinstance(n, (ast.Try, ast.TryStar)) for n in ast.walk(tree))
    int_parameters = {binding for n in ast.walk(tree)
                      if isinstance(n, ast.arg) and isinstance(n.annotation, ast.Name)
                      and n.annotation.id == "int" and n.annotation._binding is None
                      and (binding := getattr(n, "_binding", None)) is not None
                      and not table.bindings[binding].rebound}

    def safe_rounding(value: ast.expr) -> bool:
        if (isinstance(value, ast.BinOp) and isinstance(value.op, ast.Div)
                and isinstance(value.left, ast.Name) and value.left._binding in int_parameters
                and isinstance(value.right, ast.Constant)
                and type(value.right.value) in (int, float) and 2 <= value.right.value <= 2**63):
            # Division of a native int by at least two stays in the int range
            # after rounding even if binary64 rounds the input away from zero.
            return True
        literal = _literal_scalar(value)
        return (literal is not None and type(literal.value) in (int, float)
                and -2**63 <= literal.value < 2**63)

    for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
        member = _qualified_import(call.func, paths).removeprefix("math.")
        if member not in returns:
            continue
        root = call.func.value if isinstance(call.func, ast.Attribute) else call.func
        binding = root._binding
        before_import = min(pos for _, pos in imports[binding]) >= (root.lineno, root.col_offset)
        keys = [kw.arg for kw in call.keywords]
        if (before_import or escaped or len(call.args) != (2 if member in ("isclose", "pow") else 1)
                or any(isinstance(a, ast.Starred) for a in call.args)
                or keys and (member != "isclose" or len(set(keys)) != len(keys)
                             or not set(keys) <= {"abs_tol", "rel_tol"})):
            # V's math module has no isclose for an unlowered call to reach.
            if member == "isclose":
                call._stdlib_operation = "__py2v__.math_isclose_arguments"
            continue
        # Qualified rounding already has an emitter. Preserve its existing
        # behavior and apply the checked call to the missing from-import form.
        if isinstance(call.func, ast.Attribute) and member in ("ceil", "trunc"):
            continue
        if handlers and member in ("ceil", "trunc") and not safe_rounding(call.args[0]):
            call._stdlib_operation = "__py2v__.math_exception"
            continue
        if handlers and any(
                (literal := _literal_scalar(kw.value)) is None
                or type(literal.value) not in (int, float)
                or not literal.value >= 0
                for kw in call.keywords):
            call._stdlib_operation = "__py2v__.math_exception"
            continue
        call._stdlib_operation = "__py2v__.math_" + member
        call._api_returns = returns[member]


def _mark_numeric_methods(tree: ast.Module) -> None:
    """Leave callable names declared by the program on normal method dispatch."""
    methods = {"bit_length": "int", "is_integer": "bool"}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods.pop(node.name, None)
        elif isinstance(node, (ast.Name, ast.Attribute)) and isinstance(node.ctx, (ast.Store, ast.Del)):
            methods.pop(node.id if isinstance(node, ast.Name) else node.attr, None)
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and not node.args and not node.keywords and node.func.attr in methods):
            node._stdlib_operation = "__py2v__." + node.func.attr
            node._api_returns = methods[node.func.attr]


def _guard_nested_format_errors(tree: ast.Module) -> None:
    """A dynamic size may be invalid, and its error must not escape a handler."""
    if not any(isinstance(node, (ast.Try, ast.TryStar)) for node in ast.walk(tree)):
        return
    for node in ast.walk(tree):
        if isinstance(node, ast.FormattedValue) and isinstance(node.format_spec, ast.JoinedStr):
            if any(
                isinstance(field, ast.FormattedValue)
                and not (isinstance(field.value, ast.Constant)
                         and type(field.value.value) is int and 0 <= field.value.value < 2**63)
                for field in node.format_spec.values
            ):
                node._nested_format = "reject"


def _preserve_untranslated_format_fields(tree: ast.Module) -> None:
    """Keep previous emission when a nested size references an unavailable import."""
    fields = [node for node in ast.walk(tree) if isinstance(node, ast.FormattedValue)
              and isinstance(node.format_spec, ast.JoinedStr)
              and any(isinstance(part, ast.FormattedValue)
                      and getattr(part.value, "_api", "") == "__pyrt__.untranslated_import"
                      for part in node.format_spec.values)]
    # A newly supported operation may enable this file to build. Keep the
    # refusal in that case so its formatting cannot silently lose the field.
    if fields and not any(
        getattr(node, "_stdlib_operation", "") or isinstance(node, ast.Raise)
        or isinstance(node, ast.Import) and any(alias.name == "hashlib" for alias in node.names)
        or isinstance(node, ast.ImportFrom) and node.module == "hashlib"
        for node in ast.walk(tree)
    ):
        for field in fields:
            field._nested_format = "legacy"


def _inline_local_raises(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> bool:
    """Inline an adjacent constructor whose local value is read only by raise."""
    if table is None or any(scope.has_star_import for scope in table.scopes):
        return False
    reads: Dict[int, List[ast.Name]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in {"locals", "vars", "eval", "exec"}:
                return False
            if (binding := getattr(node, "_binding", None)) is not None:
                reads.setdefault(binding, []).append(node)
    exceptions = _builtin_exception_names()
    changed = False
    for owner in list(ast.walk(tree)):
        for _, statements in ast.iter_fields(owner):
            if not isinstance(statements, list):
                continue
            for index in range(len(statements) - 2, -1, -1):
                assign, raised = statements[index:index + 2]
                if not (isinstance(assign, ast.Assign) and len(assign.targets) == 1
                        and isinstance(assign.targets[0], ast.Name)
                        and isinstance(assign.value, ast.Call) and isinstance(assign.value.func, ast.Name)
                        and assign.value.func.id in exceptions
                        and getattr(assign.value.func, "_binding", None) is None
                        and isinstance(raised, ast.Raise) and isinstance(raised.exc, ast.Name)):
                    continue
                target = assign.targets[0]
                binding = getattr(target, "_binding", None)
                if (binding is None or reads.get(binding) != [raised.exc]
                        or table.bindings[binding].rebound or table.bindings[binding].captured
                        or table.scopes[table.bindings[binding].scope].kind != "function"):
                    continue
                raised.exc = assign.value
                del statements[index]
                changed = True
    return changed


def _mark_length_extremes(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Select the string-array specialization only for the actual builtin names."""
    if table is None or any(scope.has_star_import for scope in table.scopes):
        return
    handlers = any(isinstance(node, (ast.Try, ast.TryStar)) for node in ast.walk(tree))
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in ("max", "min") and node.func._binding is None
                and len(node.args) == 1 and not isinstance(node.args[0], ast.Starred)
                and len(node.keywords) == 1 and node.keywords[0].arg == "key"):
            continue
        key = node.keywords[0].value
        if not (isinstance(key, ast.Name) and key.id == "len" and key._binding is None):
            continue
        values = node.args[0]
        nonempty = (isinstance(values, ast.List)
                    and any(not isinstance(item, ast.Starred) for item in values.elts))
        node._stdlib_operation = ("__py2v__.length_extreme_exception"
                                  if handlers and not nonempty else "__py2v__.length_extreme")
        node._api_returns = "str"


def _select_target_definitions(tree, table, project) -> bool:
    """Choose definition branches fixed by the native translation target."""
    if table is None:
        return False
    paths = _stable_import_paths(tree, table)
    if not paths and not any(isinstance(stmt, ast.Try) for stmt in tree.body):
        return False
    written = {_qualified_import(node, paths) for node in ast.walk(tree)
               if isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load)}
    values = {"sys.platform": sys.platform, "os.name": os.name, "sys.version_info": sys.version_info}
    compares = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
                ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge}
    missing = object()
    externals = project.externals if project is not None else {}

    def value(node):
        path = _qualified_import(node, paths)
        if path in values and path not in written:
            return values[path], True
        if path.startswith("sys.version_info.") and "sys.version_info" not in written and path not in written:
            field = path.rsplit(".", 1)[1]
            if field in ("major", "minor", "micro", "releaselevel", "serial"):
                return getattr(sys.version_info, field), True
        if isinstance(node, ast.Subscript):
            source, target = value(node.value)
            if source is sys.version_info:
                index = node.slice
                try:
                    if isinstance(index, ast.Slice):
                        parts = [ast.literal_eval(item) if item is not None else None
                                 for item in (index.lower, index.upper, index.step)]
                        return source[slice(*parts)], True
                    return source[ast.literal_eval(index)], True
                except (ValueError, TypeError, IndexError):
                    pass
        try:
            return ast.literal_eval(node), False
        except (ValueError, TypeError):
            return missing, False

    def condition(node) -> Optional[bool]:
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            test = condition(node.operand)
            return None if test is None else not test
        if isinstance(node, ast.BoolOp):
            stop = isinstance(node.op, ast.Or)
            for operand in node.values:
                test = condition(operand)
                if test is None or test == stop:
                    return test
            return not stop
        if not isinstance(node, ast.Compare):
            return None
        left, target = value(node.left)
        for op, right_node in zip(node.ops, node.comparators):
            right, right_target = value(right_node)
            compare = compares.get(type(op))
            if compare is None or left is missing or right is missing or not (target or right_target):
                return None
            try:
                if not compare(left, right):
                    return False
            except TypeError:
                return None
            left, target = right, right_target
        return True

    def imported(statement) -> Optional[bool]:
        if isinstance(statement, ast.Import):
            for alias in statement.names:
                if alias.name in externals:
                    continue
                if alias.name not in sys.stdlib_module_names:
                    return None
                if importlib.util.find_spec(alias.name) is None:
                    return False
            return True
        if not isinstance(statement, ast.ImportFrom):
            return None
        module = statement.module or ""
        if statement.level:
            if project is None or not project.module_name:
                return None
            package = project.module_name if project.is_package else project.module_name.rpartition(".")[0]
            try:
                module = importlib.util.resolve_name("." * statement.level + module, package)
            except ImportError:
                return None
        info = externals.get(module)
        if info is None:
            return None
        exports = set(info.get("variables", {})) | set(info.get("classes", {})) | set(info.get("functions", {}))
        if all(alias.name in exports or module + "." + alias.name in externals for alias in statement.names):
            return True
        return None

    def candidate(node) -> bool:
        classes = False
        functions = set()
        pending = [node]
        while pending:
            item = pending.pop()
            if isinstance(item, ast.ClassDef):
                classes = True
            elif isinstance(item, ast.FunctionDef):
                if item.name in functions:
                    return True
                functions.add(item.name)
            elif isinstance(item, (ast.If, ast.Try, ast.ExceptHandler)):
                pending.extend(ast.iter_child_nodes(item))
        return classes

    class Select(ast.NodeTransformer):
        changed = False

        def visit_If(self, node):
            if candidate(node) and (yes := condition(node.test)) is not None:
                self.changed = True
                return self.visit(ast.Module(body=node.body if yes else node.orelse, type_ignores=[])).body
            return self.generic_visit(node)

        def visit_Try(self, node):
            if not candidate(node) or len(node.handlers) != 1:
                return self.generic_visit(node)
            handler = node.handlers[0]
            if (not isinstance(handler.type, ast.Name) or handler.type.id != "ImportError"
                    or getattr(handler.type, "_binding", None) is not None or handler.name):
                return self.generic_visit(node)
            retained = []
            for stmt in node.body:
                if not isinstance(stmt, (ast.Import, ast.ImportFrom)):
                    break
                status = imported(stmt)
                if status is None:
                    return self.generic_visit(node)
                if not status:
                    self.changed = True
                    chosen = retained + handler.body + node.finalbody
                    return self.visit(ast.Module(body=chosen, type_ignores=[])).body
                retained.append(stmt)
            if retained and all(isinstance(stmt, ast.FunctionDef) and not stmt.decorator_list
                                and not stmt.args.defaults and not any(stmt.args.kw_defaults)
                                for stmt in node.body[len(retained):]):
                self.changed = True
                chosen = node.body + node.orelse + node.finalbody
                return self.visit(ast.Module(body=chosen, type_ignores=[])).body
            return self.generic_visit(node)

    selector = Select()
    selector.visit(tree)
    return selector.changed


def _mark_project_class_references(tree, table, project):
    """Keep the import's defining class beside the spelling used in this file."""
    raw = getattr(tree, "_infer_raw", None)
    if project is None or project.module_name is None or table is None or raw is None:
        return
    local = {node._binding: node for node in tree.body if isinstance(node, ast.ClassDef)
             and not table.bindings[node._binding].rebound}

    def class_path(path: str) -> str:
        seen = set()
        while path not in seen:
            seen.add(path)
            module, _, name = path.rpartition(".")
            summary = project.externals.get(module, {})
            if name in summary.get("classes", {}):
                return summary["module"] + "." + name
            value = summary.get("variables", {}).get(name, {}).get("inferred") or {}
            if value.get("k") != "class":
                return ""
            path = value["name"]
        return ""

    for node in ast.walk(tree):
        if not isinstance(node, (ast.Name, ast.Attribute)) or not isinstance(node.ctx, ast.Load):
            continue
        if isinstance(node, ast.Name) and (cls := local.get(getattr(node, "_binding", None))):
            node._class_path = project.module_name + "." + cls.name
            continue
        api = getattr(node, "_api", "")
        path = api.removeprefix("__project_type__.") if api.startswith("__project_type__.") else raw.qname(node)
        if not path:
            type_id = getattr(node, "_type", None)
            if type_id is not None:
                item = raw.p.types[type_id]
                if item["k"] == "class" and item.get("class_binding") is None:
                    path = item["name"]
        if path and (resolved := class_path(path)):
            node._class_path = resolved

    def ancestry(path: str, target: str, seen: Set[str]) -> Optional[bool]:
        if path == target:
            return True
        if path in seen:
            return None
        owner, _, name = path.rpartition(".")
        summary = project.externals.get(owner, {}).get("classes", {}).get(name)
        if summary is None:
            return None
        bases = []
        for base in summary.get("bases", []):
            if base == "object":
                continue
            resolved = class_path(base if "." in base else owner + "." + base)
            bases.append(ancestry(resolved, target, seen | {path}) if resolved else None)
        return True if True in bases else None if None in bases else False

    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "isinstance" and getattr(node.func, "_binding", None) is None
                and len(node.args) == 2 and not node.keywords and isinstance(node.args[0], ast.Name)):
            continue
        subject, target = node.args
        target_path = getattr(target, "_class_path", "")
        type_id = getattr(subject, "_type", None)
        if not target_path or type_id is None:
            continue
        value = raw.p.types[type_id]
        if value["k"] != "instance":
            continue
        cls = local.get(value.get("class_binding"))
        subject_path = (project.module_name + "." + cls.name if cls else class_path(value["name"]))
        if subject_path and (result := ancestry(subject_path, target_path, set())) is not None:
            node._isinstance_nominal = "true" if result else "false"


def _drop_mypyc_metadata(tree: ast.Module, table: symbols.SymbolTable,
                         project: Optional[ProjectFacts]) -> None:
    """mypyc_attr is an identity decorator when running Python source."""
    if project is not None and "mypy_extensions" in project.externals:
        return
    paths = _stable_import_paths(tree, table)
    for fn in tree.body:
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        fn.decorator_list = [decorator for decorator in fn.decorator_list if not (
            isinstance(decorator, ast.Call)
            and _qualified_import(decorator.func, paths) == "mypy_extensions.mypyc_attr"
            and all(isinstance(arg, ast.Constant) for arg in decorator.args)
            and all(kw.arg is not None and isinstance(kw.value, ast.Constant)
                    for kw in decorator.keywords))]


def _lower_python_version_components(tree: ast.Module, table: symbols.SymbolTable) -> None:
    """Numeric version tests in native V use the Python frontend's version."""
    paths = _stable_import_paths(tree, table)
    version_path = "sys.version_info"
    if not {"sys", version_path}.intersection(paths.values()):
        return
    if any(isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load)
           and _qualified_import(node, paths) == version_path for node in ast.walk(tree)):
        return
    fields = {"major": 0, "minor": 1, "micro": 2}

    class Lower(ast.NodeTransformer):
        def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
            if (isinstance(node.ctx, ast.Load) and node.attr in fields
                    and _qualified_import(node.value, paths) == version_path):
                value = sys.version_info[fields[node.attr]]
                return ast.copy_location(ast.Constant(value=value), node)
            return self.generic_visit(node)

        def visit_Subscript(self, node: ast.Subscript) -> ast.AST:
            if (isinstance(node.ctx, ast.Load) and _qualified_import(node.value, paths) == version_path
                    and isinstance(node.slice, (ast.Constant, ast.UnaryOp))):
                try:
                    index = ast.literal_eval(node.slice)
                except (ValueError, TypeError):
                    index = None
                if type(index) is int and -5 <= index < 5 and index % 5 < 3:
                    return ast.copy_location(ast.Constant(value=sys.version_info[index]), node)
            return self.generic_visit(node)

    Lower().visit(tree)


def _lower_scalar_aliases(tree: ast.Module, table: symbols.SymbolTable) -> None:
    """Choose the native representation of stable module aliases from their constants."""
    annotations = infer.annotation_expressions(tree)
    used = {getattr(node, "_binding", None) for node in annotations
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)}
    paths = _stable_import_paths(tree, table)
    constants: Dict[int, int] = {}
    aliases: Dict[int, Tuple[str, ast.stmt]] = {}
    declared: Dict[int, List[int]] = {}
    binary = {
        ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow,
        ast.LShift: operator.lshift, ast.RShift: operator.rshift,
        ast.BitAnd: operator.and_, ast.BitOr: operator.or_, ast.BitXor: operator.xor,
    }
    unary = {ast.UAdd: operator.pos, ast.USub: operator.neg, ast.Invert: operator.invert}

    def integer(value: ast.expr) -> Optional[int]:
        if isinstance(value, ast.Constant) and type(value.value) is int:
            return value.value if value.value.bit_length() <= 256 else None
        if isinstance(value, ast.Name):
            return constants.get(getattr(value, "_binding", None))
        if isinstance(value, ast.UnaryOp) and type(value.op) in unary:
            operand = integer(value.operand)
            return unary[type(value.op)](operand) if operand is not None else None
        if isinstance(value, ast.BinOp) and type(value.op) in binary:
            left, right = integer(value.left), integer(value.right)
            if left is None or right is None:
                return None
            if isinstance(value.op, (ast.Pow, ast.LShift, ast.RShift)) and not 0 <= right <= 256:
                return None
            try:
                result = binary[type(value.op)](left, right)
            except ZeroDivisionError:
                return None
            return result if result.bit_length() <= 256 else None
        return None

    for statement in tree.body:
        annotation = None
        if isinstance(statement, ast.AnnAssign):
            target, value, annotation = statement.target, statement.value, statement.annotation
        elif isinstance(statement, ast.Assign) and len(statement.targets) == 1:
            target, value = statement.targets[0], statement.value
        else:
            continue
        if not isinstance(target, ast.Name) or value is None:
            continue
        binding = getattr(target, "_binding", None)
        if binding is None or table.bindings[binding].rebound or table.bindings[binding].declared_global:
            continue
        marker = _qualified_import(annotation, paths) if annotation is not None else ""
        if (isinstance(value, ast.Name) and getattr(value, "_binding", None) is None
                and value.id in ("int", "bool")
                and (marker in ("typing.TypeAlias", "typing_extensions.TypeAlias")
                     or (annotation is None and binding in used))):
            aliases[binding] = (value.id, statement)
            continue
        exact = integer(value)
        if exact is None:
            continue
        constants[binding] = exact
        # Fold exact, stable wide constant expressions in Python before choosing
        # a machine type. V must never evaluate their intermediate arithmetic.
        if not isinstance(value, ast.Constant) and not -(2**63) <= exact < 2**63:
            statement.value = ast.copy_location(ast.Constant(value=exact), value)
        if isinstance(annotation, ast.Name):
            alias = getattr(annotation, "_binding", None)
            if alias is not None:
                declared.setdefault(alias, []).append(exact)

    representations = {}
    for binding, (native, statement) in aliases.items():
        values = declared.get(binding, [])
        if native == "int" and values and min(values) >= 0 and max(values) >= 2**63:
            native = "u64"
        representations[binding] = native
        statement._native_type_alias = native
    for node in annotations:
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            native = representations.get(getattr(node, "_binding", None))
            if native:
                node.id = native
                del node._binding
    wide_constants = {binding for binding, value in constants.items() if value >= 2**63}
    if wide_constants:
        for node in ast.walk(tree):
            if (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
                    and getattr(node, "_binding", None) in wide_constants):
                node._native_unsigned_constant = True

    # A constant expression forming the right-hand mask must be evaluated
    # exactly in Python, not narrowed during V's intermediate shifts/powers.
    # Fold only the operand of `&` and only when its full value fits u64;
    # general arithmetic still goes through the width/refusal checks.
    # Recursively visiting *every* AST node exhausts Python's recursion
    # limit on deeply nested programs even when no mask is present. Traverse
    # iteratively and examine only the two operands of a bit-and node.
    for node in ast.walk(tree):
        if not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.BitAnd):
            continue
        for attr in ("left", "right"):
            operand = getattr(node, attr)
            if isinstance(operand, (ast.Constant, ast.Name)):
                continue
            exact = integer(operand)
            if exact is not None and 0 <= exact < 2**64:
                setattr(node, attr, ast.copy_location(ast.Constant(value=exact), operand))

    # Do not let a constant-only local `1 << 63` acquire V's signed `int`
    # representation. When stable and within u64, its exact value is known.
    local_wide: Set[int] = set()
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for stmt in fn.body:
            if isinstance(stmt, ast.AnnAssign):
                target, value = stmt.target, stmt.value
            elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                target, value = stmt.targets[0], stmt.value
            else:
                continue
            if not isinstance(target, ast.Name) or value is None:
                continue
            binding = getattr(target, "_binding", None)
            if binding is None:
                continue
            info = table.bindings[binding]
            if info.rebound or info.captured or info.declared_global or info.declared_nonlocal:
                continue
            exact = integer(value)
            if exact is None or not 2**63 <= exact < 2**64:
                continue
            stmt.value = ast.copy_location(ast.Constant(value=exact), value)
            local_wide.add(binding)
    if local_wide:
        for node in ast.walk(tree):
            if (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
                    and getattr(node, "_binding", None) in local_wide):
                node._native_unsigned_constant = True

    # Fold a constant expression as a whole when its final value fits native
    # int but an intermediate would overflow. Folding the children first would
    # wrongly refuse `(1 << 62) * 2 // 2`, although its result fits. Walk
    # iteratively to avoid introducing a deep-AST recursion failure.
    parents: Dict[int, Tuple[ast.AST, str, Optional[int]]] = {}
    nodes = list(ast.walk(tree))
    for parent in nodes:
        for field, value in ast.iter_fields(parent):
            if isinstance(value, ast.expr):
                parents[id(value)] = (parent, field, None)
            elif isinstance(value, list):
                for index, element in enumerate(value):
                    if isinstance(element, ast.expr):
                        parents[id(element)] = (parent, field, index)
    for node in nodes:
        if not isinstance(node, ast.BinOp):
            continue
        # Bit masks and class defaults participate in unsigned/native alias
        # representation proofs. A numerically equal folded zero there is
        # not evidence that the containing storage type is safe.
        if not isinstance(node.op, (ast.Add, ast.Sub, ast.Mult,
                                    ast.FloorDiv, ast.Mod, ast.RShift)):
            continue
        cursor = node
        in_typed_storage = False
        while id(cursor) in parents:
            cursor = parents[id(cursor)][0]
            if isinstance(cursor, (ast.AnnAssign, ast.ClassDef)):
                in_typed_storage = True
                break
        if in_typed_storage:
            continue
        # Constrain both recursive exact evaluation and its cost. The large
        # chains that cannot be proven remain under the existing wide guard.
        descendants = []
        for item in ast.walk(node):
            descendants.append(item)
            if len(descendants) > 128:
                break
        if len(descendants) > 128:
            continue
        try:
            final = integer(node)
            intermediate_wide = any(
                isinstance(item, (ast.BinOp, ast.UnaryOp)) and item is not node
                and (part := integer(item)) is not None
                and not -(2**63) <= part < 2**63
                for item in descendants)
        except (RecursionError, OverflowError, ValueError):
            continue
        if final is None or not -(2**63) <= final < 2**63 or not intermediate_wide:
            continue
        location = parents.get(id(node))
        if location is None:
            continue
        parent, field, index = location
        replacement = ast.copy_location(ast.Constant(value=final), node)
        if index is None:
            setattr(parent, field, replacement)
        else:
            getattr(parent, field)[index] = replacement


def _lower_unsigned_method_references(tree: ast.Module, table: symbols.SymbolTable) -> None:
    """Use native bit functions for callable declarations with an unsigned parameter."""
    paths = _stable_import_paths(tree, table)

    def builtin(node: ast.AST, name: str) -> bool:
        return (isinstance(node, ast.Name) and node.id == name
                and getattr(node, "_binding", None) is None)

    for stmt in tree.body:
        if not (isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name)
                and isinstance(stmt.annotation, ast.Subscript) and isinstance(stmt.value, ast.Call)):
            continue
        annotation, call = stmt.annotation, stmt.value
        if _qualified_import(annotation.value, paths) not in ("typing.Callable", "collections.abc.Callable"):
            continue
        if not (isinstance(annotation.slice, ast.Tuple) and len(annotation.slice.elts) == 2):
            continue
        params, result = annotation.slice.elts
        if not (isinstance(params, ast.List) and len(params.elts) == 1
                and builtin(params.elts[0], "u64") and builtin(result, "int")):
            continue
        if not (builtin(call.func, "getattr") and not call.keywords and len(call.args) in (2, 3)
                and builtin(call.args[0], "int") and isinstance(call.args[1], ast.Constant)
                and call.args[1].value in ("bit_count", "bit_length")):
            continue
        if len(call.args) == 3:
            fallback = call.args[2]
            if not (isinstance(fallback, ast.Lambda) and not fallback.args.defaults
                    and all(default is None for default in fallback.args.kw_defaults)):
                continue
        method = call.args[1].value
        if not hasattr(int, method):
            continue
        reference = ast.copy_location(ast.Name(id=method, ctx=ast.Load()), call)
        reference._api = "__py2v__.unsigned_" + method
        reference._frozen_literal = True
        stmt.value = reference


def _mark_local_sequence_rebindings(tree: ast.Module, table: symbols.SymbolTable) -> None:
    """A sequence read locally and rebound to a tuple needs no caller-side mutation."""
    paths = _stable_import_paths(tree, table)
    uses: dict[int, list[tuple[ast.Name, ast.AST]]] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            if isinstance(child, ast.Name) and (binding := getattr(child, "_binding", None)) is not None:
                uses.setdefault(binding, []).append((child, parent))

    def builtin(node: ast.AST, name: str) -> bool:
        return (isinstance(node, ast.Name) and node.id == name
                and getattr(node, "_binding", None) is None)

    def tuple_value(node: ast.AST) -> bool:
        return isinstance(node, ast.Tuple) or isinstance(node, ast.Call) and builtin(node.func, "tuple")

    for arg in (node for node in ast.walk(tree) if isinstance(node, ast.arg)):
        ann = arg.annotation
        if not isinstance(ann, ast.Subscript):
            continue
        origin = _qualified_import(ann.value, paths)
        if not (builtin(ann.value, "tuple") or origin in ("typing.Tuple", "typing.Sequence", "collections.abc.Sequence")):
            continue
        accesses = uses.get(getattr(arg, "_binding", -1), [])
        rebound = False
        for name, parent in accesses:
            if isinstance(name.ctx, ast.Store) and isinstance(parent, ast.Assign) and tuple_value(parent.value):
                rebound = True
            elif isinstance(name.ctx, ast.Load) and (
                    isinstance(parent, ast.Call) and builtin(parent.func, "len") and parent.args == [name]
                    or isinstance(parent, (ast.For, ast.comprehension)) and parent.iter is name
                    or isinstance(parent, ast.UnaryOp) and isinstance(parent.op, ast.Not)
                    or isinstance(parent, (ast.If, ast.While)) and parent.test is name):
                continue
            else:
                break
        else:
            if rebound:
                arg._local_sequence_rebind = True


def _mark_scheduling_refusals(tree: ast.Module, table: symbols.SymbolTable, path: str) -> None:
    """Preserve directly inlined awaits and refuse bodies needing a scheduler."""
    paths = _stable_import_paths(tree, table)
    await_nodes = [node for node in ast.walk(tree) if isinstance(node, ast.Await)]
    if not await_nodes and not any(p.startswith(("asyncio", "concurrent")) for p in paths.values()):
        return
    local_coroutines = {binding for node in ast.walk(tree) if isinstance(node, ast.AsyncFunctionDef)
                        and (binding := getattr(node, "_binding", None)) is not None
                        and not table.bindings[binding].rebound}
    awaited = {id(node.value) for node in await_nodes}

    def local_call(node: ast.AST) -> bool:
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and getattr(node.func, "_binding", None) in local_coroutines)

    def wrapper(node: ast.AST) -> bool:
        # These are the backend's existing synchronous lowerings.
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "asyncio"
                and len(node.args) == 1 and not node.keywords and local_call(node.args[0])
                and (_qualified_import(node.func, paths) == "asyncio.run"
                     or (_qualified_import(node.func, paths) == "asyncio.create_task"
                         and id(node) in awaited)))

    inline_members = {id(node.func) for node in ast.walk(tree)
                      if isinstance(node, ast.Call) and wrapper(node)}

    class Refuse(ast.NodeVisitor):
        function: Optional[Union[ast.FunctionDef, ast.AsyncFunctionDef]] = None

        def mark(self, operation: str) -> None:
            fn = self.function
            if fn is not None and not getattr(fn, "_scheduling_refusal", ""):
                fn._scheduling_file = path
                fn._scheduling_refusal = f"py2v_unsupported_coroutine: {fn.name} requires {operation}"

        def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
            enclosing = self.function
            for value in node.decorator_list + node.args.defaults + [
                    value for value in node.args.kw_defaults if value is not None]:
                self.visit(value)
            self.function = node
            for statement in node.body:
                self.visit(statement)
            self.function = enclosing

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
            self.visit(node.target)
            if node.value is not None:
                self.visit(node.value)

        def visit_Await(self, node: ast.Await) -> None:
            if not (local_call(node.value) or wrapper(node.value)):
                self.mark("an awaitable with unknown scheduling")
            self.generic_visit(node)

        def visit_Attribute(self, node: ast.Attribute) -> None:
            if id(node) not in inline_members:
                self.check_import(node)
            self.generic_visit(node)

        def visit_Name(self, node: ast.Name) -> None:
            self.check_import(node)

        def check_import(self, node: ast.AST) -> None:
            name = _qualified_import(node, paths)
            if name.startswith(("asyncio.", "concurrent.futures.")):
                self.mark(name)

    Refuse().visit(tree)


def _mark_nominal_enums(tree: ast.Module, table: symbols.SymbolTable, named_only: bool = False) -> None:
    """Retain native members for representable integer enums."""
    candidates = [cls for cls in tree.body if isinstance(cls, ast.ClassDef) and len(cls.bases) == 1
                  and not cls.keywords and not cls.decorator_list]
    if not candidates:
        return
    paths = _stable_import_paths(tree, table)
    for enum in candidates:
        if _qualified_import(enum.bases[0], paths) != "enum.Enum":
            continue
        members: Dict[str, int] = {}
        automatic: List[ast.Assign] = []
        methods: List[ast.FunctionDef] = []
        instance_methods: List[ast.FunctionDef] = []
        for statement in enum.body:
            if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant) \
                    and isinstance(statement.value.value, str):
                continue
            if (isinstance(statement, ast.Assign) and len(statement.targets) == 1
                    and isinstance(target := statement.targets[0], ast.Name)
                    and target.id.isascii() and target.id[0].isalpha()
                    and target.id not in members):
                value = statement.value
                if isinstance(value, ast.Constant) and type(value.value) is int and 0 <= value.value < 2**31:
                    members[target.id] = value.value
                elif (isinstance(value, ast.Call) and _qualified_import(value.func, paths) == "enum.auto"
                      and not value.args and not value.keywords):
                    automatic.append(statement)
                    members[target.id] = len(automatic)
                else:
                    break
            elif (isinstance(statement, ast.FunctionDef) and len(statement.decorator_list) == 1
                  and isinstance(decorator := statement.decorator_list[0], ast.Name)
                  and decorator.id == "classmethod" and getattr(decorator, "_binding", None) is None
                  and (parameters := statement.args.posonlyargs + statement.args.args)
                  and parameters[0].arg == "cls"):
                methods.append(statement)
            elif (isinstance(statement, ast.FunctionDef) and not statement.decorator_list
                    and (parameters := statement.args.posonlyargs + statement.args.args)
                    and parameters[0].arg == "self" and not _is_generator(statement)
                    and not statement.name.startswith(("_", "py2v_enum_"))
                    and statement.name not in ("name", "value", "str")):
                instance_methods.append(statement)
            else:
                break
        else:
            if not members or len({name.lower() for name in members}) != len(members):
                continue
            if set(members) & {"name", "value"}:
                continue
            uppercase = all(name.isupper() for name in members)
            if automatic:
                if named_only and uppercase:
                    continue
                if len(automatic) == len(members) and not methods and not instance_methods:
                    for number, assignment in enumerate(automatic, 1):
                        assignment.value = ast.copy_location(ast.Constant(value=number), assignment.value)
                    if uppercase:
                        enum.bases[0]._api = "__py2v__.nominal_enum"
                    else:
                        enum.bases[0]._api = "__py2v__.named_enum"
                        enum._named_enum_members = list(members)
                continue
            if len(set(members.values())) != len(members):
                continue
            if instance_methods and not methods:
                enum.bases[0]._api = "__py2v__.named_enum"
                enum._named_enum_members = list(members)
                continue
            if named_only or not methods or instance_methods or not uppercase:
                continue
            reads = []
            for method in methods:
                receiver = (method.args.posonlyargs + method.args.args)[0]
                binding = getattr(receiver, "_binding", None)
                parts = list(ast.walk(method))
                attributes = [part for part in parts if isinstance(part, ast.Attribute)
                              and isinstance(part.value, ast.Name)
                              and getattr(part.value, "_binding", None) == binding]
                if (binding is None or any(part.attr not in members for part in attributes)
                        or sum(isinstance(part, ast.Name) and getattr(part, "_binding", None) == binding
                               for part in parts) != len(attributes)):
                    break
                reads.extend(part.value for part in attributes)
            else:
                if reads:
                    # An unannotated selector still returns an enum, not dynamic Any.
                    def member_result(value: Optional[ast.expr], binding: int) -> bool:
                        if isinstance(value, ast.Attribute) and isinstance(value.value, ast.Name):
                            return (getattr(value.value, "_binding", None) == binding
                                    and value.attr in members)
                        if isinstance(value, ast.IfExp):
                            return (member_result(value.body, binding)
                                    and member_result(value.orelse, binding))
                        return False

                    for method in methods:
                        if method.returns is not None or len(method.body) != 1:
                            continue
                        statement = method.body[0]
                        receiver = (method.args.posonlyargs + method.args.args)[0]
                        if (isinstance(statement, ast.Return)
                                and member_result(statement.value, receiver._binding)):
                            method.returns = ast.copy_location(
                                ast.Name(id=enum.name, ctx=ast.Load()), statement)
                            method.returns._binding = enum._binding
                    enum.bases[0]._api = "__py2v__.nominal_enum"
                    for read in reads:
                        read.id = enum.name
                        read._binding = enum._binding


def _type_checking_tests(tree: ast.Module, table: symbols.SymbolTable) -> Set[int]:
    """Resolve TYPE_CHECKING through stable imports, including aliases."""
    imported: Dict[int, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == "typing":
            for alias in node.names:
                if alias.name == "TYPE_CHECKING":
                    imported[getattr(alias, "_binding", -1)] = "typing.TYPE_CHECKING"
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "typing":
                    imported[getattr(alias, "_binding", -1)] = "typing"
    imported = {key: value for key, value in imported.items()
                if key >= 0 and not table.bindings[key].rebound}

    def qualified(node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return imported.get(getattr(node, "_binding", -1), "")
        if isinstance(node, ast.Attribute):
            base = qualified(node.value)
            return base + "." + node.attr if base else ""
        return ""

    attribute_written = any(isinstance(node, ast.Attribute)
                            and isinstance(node.ctx, (ast.Store, ast.Del))
                            and qualified(node) == "typing.TYPE_CHECKING"
                            for node in ast.walk(tree))
    return {id(node.test) for node in ast.walk(tree)
            if isinstance(node, ast.If) and qualified(node.test) == "typing.TYPE_CHECKING"
            and (not attribute_written or isinstance(node.test, ast.Name))}


def _project_type_imports(parsed: List[Tuple[str, bool, ast.Module, symbols.SymbolTable]],
                          root: str) -> Dict[str, List[Dict[str, str]]]:
    """Keep type-only bindings and accept edges only while V modules stay acyclic."""
    modules = {name for name, _, _, _ in parsed}
    prefix = os.path.basename(os.path.abspath(root)) + "."
    aliases = {name: name for name in modules}
    for name in sorted(modules):
        other = name[len(prefix):] if name.startswith(prefix) else prefix + name
        aliases.setdefault(other, name)

    def canonical(path: str) -> str:
        parts = path.split(".")
        for size in range(len(parts), 0, -1):
            base = aliases.get(".".join(parts[:size]))
            if base is not None:
                return ".".join([base] + parts[size:])
        return ""

    owners: Dict[str, str] = {}
    classes: Set[str] = set()
    imports: Dict[str, List[Tuple[str, str, bool]]] = {}
    dependencies: Dict[str, List[str]] = {}
    packages = {name for name, is_package, _, _ in parsed if is_package}
    exports: Dict[str, str] = {}
    for name, is_package, tree, table in parsed:
        package = name if is_package else name.rpartition(".")[0]
        # Exactly the package merge and byte sanitization used by v_module_for_pkg.
        package = package or prefix[:-1]
        owners[name] = "py_" + ("".join(
            chr(ch) if 65 <= ch <= 90 or 97 <= ch <= 122 or 48 <= ch <= 57 else "_"
            for ch in package.encode("utf-8")).lstrip("_") or "root")
        tests = _type_checking_tests(tree, table)
        imports[name] = []
        dependencies[name] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                binding = getattr(node, "_binding", -1)
                if binding >= 0 and table.scopes[table.bindings[binding].scope].kind == "module":
                    classes.add(name + "." + node.name)

        def collect(node: ast.AST, type_only: bool = False, *, name: str = name,
                    package: str = package, tests: Set[int] = tests,
                    table: symbols.SymbolTable = table) -> None:
            if isinstance(node, ast.If) and id(node.test) in tests:
                for child in node.body:
                    collect(child, True)
                for child in node.orelse:
                    collect(child, type_only)
                return
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                base = ""
                if isinstance(node, ast.ImportFrom):
                    if node.level:
                        components = package.split(".")
                        base = ".".join(components[:len(components) - node.level + 1])
                        if node.module:
                            base = ".".join(part for part in (base, node.module) if part)
                    else:
                        base = node.module or ""
                for alias in node.names:
                    if alias.name == "*":
                        # Star imports still create a runtime dependency.
                        imports[name].append(("", canonical(base), type_only))
                        if not type_only:
                            dependencies[name].append(canonical(base) or base)
                        continue
                    dependency = (base + "." + alias.name if isinstance(node, ast.ImportFrom)
                                  else alias.name)
                    if not type_only:
                        dependencies[name].append(canonical(dependency) or dependency)
                    target = (base + "." + alias.name if isinstance(node, ast.ImportFrom)
                              else alias.name if alias.asname else alias.name.split(".")[0])
                    local = alias.asname or alias.name.split(".")[0]
                    binding = getattr(alias, "_binding", -1)
                    stable = (binding >= 0 and not table.bindings[binding].rebound
                              and table.scopes[table.bindings[binding].scope].kind == "module")
                    imports[name].append((local if stable else "", canonical(target) or target,
                                          type_only))
                    if stable:
                        exports[name + "." + local] = canonical(target) or target
                return
            for child in ast.iter_child_nodes(node):
                collect(child, type_only)

        collect(tree)

    def owner(target: str) -> str:
        return target if target in modules else target.rpartition(".")[0]

    def resolved(target: str) -> str:
        seen: Set[str] = set()
        while target not in seen:
            if target in classes or target in modules:
                return target
            seen.add(target)
            target = exports.get(target, "")
        return ""

    graph: Dict[str, Set[str]] = {value: set() for value in owners.values()}
    for name, entries in dependencies.items():
        for target in entries:
            module = owner(target)
            if module in owners and owners[module] != owners[name]:
                graph[owners[name]].add(owners[module])

    def reaches(start: str, goal: str) -> bool:
        pending = [start]
        seen: Set[str] = set()
        while pending:
            current = pending.pop()
            if current == goal:
                return True
            if current not in seen:
                seen.add(current)
                pending.extend(graph[current] - seen)
        return False

    result: Dict[str, List[Dict[str, str]]] = {}
    for name in sorted(imports):
        result[name] = []
        for local, target, type_only in sorted(imports[name]):
            if not type_only or not local:
                continue
            target = resolved(target) or target
            module = owner(target)
            status = "unresolved"
            if (target in _runtime_classes() or target.split(".")[0] in (
                    *_RUNTIME_API_MODULES, "os", "typing")):
                status = "runtime"
            elif target in classes or target in modules and target not in packages:
                source, destination = owners[name], owners[module]
                if source == destination or not reaches(destination, source):
                    status = "acyclic"
                    if source != destination:
                        graph[source].add(destination)
                else:
                    status = "cycle"
            result[name].append({"name": local, "target": target, "status": status})
    return result


def _retain_type_imports(tree: ast.Module, table: Optional[symbols.SymbolTable],
                         project: Optional[ProjectFacts]) -> None:
    """Only annotations consume type imports; cyclic or missing classes stay dynamic."""
    if table is None:
        return
    summaries = project.externals if project is not None else {}
    entries = summaries.get(project.module_name, {}).get("type_imports", []) if project else []
    blocked = {entry["name"] for entry in entries
               if entry["status"] in ("cycle", "unresolved")}
    bindings = {binding.id for binding in table.bindings if binding.name in blocked
                and not binding.rebound and table.scopes[binding.scope].kind == "module"}
    accepted = {entry["name"]: entry["target"] for entry in entries
                if entry["status"] == "acyclic"}
    targets = {binding.id: accepted[binding.name] for binding in table.bindings
               if binding.name in accepted and not binding.rebound
               and table.scopes[binding.scope].kind == "module"}
    paths = _stable_import_paths(tree, table)

    def external(path: str) -> bool:
        parts = path.split(".")
        root = parts[0]
        known = (*_RUNTIME_API_MODULES, "typing_extensions")
        return (bool(path) and root not in sys.stdlib_module_names and root not in known
                and not any(".".join(parts[:end]) in summaries for end in range(1, len(parts) + 1)))

    # Runtime imports that cannot be reached through a project or a known adapter.
    tree._external_imports = {binding: path for binding, path in paths.items() if external(path)}
    bindings.update(tree._external_imports)

    def unavailable(node: ast.AST) -> bool:
        path = _qualified_import(node, paths)
        return path.startswith(("asyncio.", "concurrent.futures."))

    if not (bindings or targets or any(path.startswith(("asyncio", "concurrent"))
                                      for path in paths.values())):
        return

    def qualified(node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return targets.get(getattr(node, "_binding", -1), "")
        if isinstance(node, ast.Attribute):
            base = qualified(node.value)
            return base + "." + node.attr if base else ""
        return ""

    class Fallback(ast.NodeTransformer):
        @staticmethod
        def blocked_root(node: ast.AST) -> bool:
            while isinstance(node, ast.Attribute):
                node = node.value
            return isinstance(node, ast.Name) and getattr(node, "_binding", -1) in bindings

        def visit_Name(self, node: ast.Name) -> ast.AST:
            if self.blocked_root(node) or unavailable(node):
                return ast.copy_location(ast.Name(id="Any", ctx=ast.Load()), node)
            if target := qualified(node):
                node._api = "__project_type__." + target
            return node

        def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
            if self.blocked_root(node) or unavailable(node):
                return ast.copy_location(ast.Name(id="Any", ctx=ast.Load()), node)
            if target := qualified(node):
                node._api = "__project_type__." + target
            return self.generic_visit(node)

        def visit_Subscript(self, node: ast.Subscript) -> ast.AST:
            if self.blocked_root(node.value) or unavailable(node.value):
                return ast.copy_location(ast.Name(id="Any", ctx=ast.Load()), node)
            return self.generic_visit(node)

    for node in ast.walk(tree):
        if isinstance(node, ast.arg) and node.annotation is not None:
            node.annotation = Fallback().visit(node.annotation)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.returns is not None:
            node.returns = Fallback().visit(node.returns)
        elif isinstance(node, ast.AnnAssign):
            node.annotation = Fallback().visit(node.annotation)


def _project_files(root: str) -> List[Tuple[str, str, bool]]:
    """Every Python file under root with its dotted module name, named as inference names
    them, so a summary and the file it describes agree."""
    directory = infer.Path(root).resolve()
    skipped = ("__pycache__", ".venv", "venv", ".git", "node_modules")
    found = []
    for path in sorted(directory.rglob("*.py"), key=lambda p: p.as_posix()):
        if path.is_symlink() or not path.is_file():
            continue
        if any(part in skipped for part in path.relative_to(directory).parts):
            continue
        name, is_package = infer._project_module(directory, path)
        found.append((str(path), name, is_package))
    return found


def write_summaries(root: str, out_path: str) -> None:
    """Summarize every module under root for the other modules (at most three rounds, as
    a summary can depend on another), and write {module name: summary} as JSON. A module
    is also listed under its name with and without the root directory's name in front,
    since a project spells its own imports either way."""
    parsed = []
    for path, name, is_package in _project_files(root):
        try:
            with open(path, "r", encoding="utf-8") as handle:
                tree = ast.parse(handle.read(), filename=path)
            table = symbols.analyze(tree)
            _mark_nominal_enums(tree, table, named_only=True)
            parsed.append((name, is_package, tree, table))
        except Exception:
            continue  # the per-file run reports what is wrong with this file
    summaries: Dict[str, Any] = {}
    for _ in range(3):
        upcoming: Dict[str, Any] = {}
        for name, is_package, tree, table in parsed:
            try:
                infer.run(tree, table, externals=summaries, module_name=name,
                          is_package=is_package)
                summary = infer.summarize(tree, table, module_name=name, is_package=is_package)
                for cls in tree.body:
                    if (members := getattr(cls, "_named_enum_members", None)) is not None:
                        data = summary["classes"].get(cls.name)
                        if data is not None:
                            data["named_enum_members"] = members
                upcoming[name] = summary
            except Exception:
                continue
        settled = json.dumps(upcoming, sort_keys=True) == json.dumps(summaries, sort_keys=True)
        summaries = upcoming
        if settled:
            break
    prefix = os.path.basename(os.path.abspath(root)) + "."
    type_imports = _project_type_imports(parsed, root)
    # Imports may be re-exported through the summaries, but they don't add V declarations.
    for name, _, _, table in parsed:
        if name in summaries:
            summaries[name]["local_bindings"] = [
                binding.name for binding in table.bindings if binding.scope == 0
                and any(how != "import" for _, _, how in binding.sites)]
    for name in summaries:
        summaries[name]["type_imports"] = type_imports.get(name, [])
    for name in list(summaries):
        other = name[len(prefix):] if name.startswith(prefix) else prefix + name
        summaries.setdefault(other, summaries[name])
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(summaries, handle)


def _load_project_facts(externals_path: str, root: str, file_path: str) -> ProjectFacts:
    with open(externals_path, "r", encoding="utf-8") as handle:
        externals = json.load(handle)
    directory = infer.Path(root).resolve()
    name, is_package = infer._project_module(directory, infer.Path(file_path).resolve())
    return ProjectFacts(externals, name, is_package)


def _infer_types(tree: ast.Module, table: Optional[symbols.SymbolTable],
                 project: Optional[ProjectFacts] = None) -> Optional[infer.TypeFacts]:
    """The types the code shows, or None for a file inference cannot handle; such a file
    is translated without them, as before inference existed."""
    if table is None:
        return None
    # Inference clears `_api` before it runs. The marks set by `_mark_runtime_api` are the
    # ones the backend knows how to emit, so they are kept across the run.
    marks = [(node, node._api) for node in ast.walk(tree) if getattr(node, "_api", "")]
    try:
        return _run_inference(tree, table, project)
    finally:
        for node, mark in marks:
            node._api = mark


def _run_inference(tree: ast.Module, table: symbols.SymbolTable,
                   project: Optional[ProjectFacts] = None) -> Optional[infer.TypeFacts]:
    try:
        if project is not None:
            return infer.run(tree, table, externals=project.externals,
                             module_name=project.module_name, is_package=project.is_package)
        return infer.run(tree, table)
    except Exception as exc:  # pragma: no cover - reported, never fatal
        print(f"py2v: types not inferred: {type(exc).__name__}: {exc}", file=sys.stderr)
        return None


_SIZED_KINDS = ("list", "dict", "set", "tuple", "tuple_of", "bytes")


def _truth_kind(node: ast.expr, facts: infer.TypeFacts) -> str:
    """The kind of a tested value: the type the code shows, else the one its annotations
    declare (inference's assumed layer)."""
    if getattr(node, "_api", "") == "__py2v__.enum_name":
        return "str"
    if getattr(node, "_api", "") in ("__py2v__.set_union", "__py2v__.set_intersection",
                                     "__py2v__.set_difference", "__py2v__.set_symmetric_difference"):
        return "set"
    type_id = getattr(node, "_assumed", None)
    if type_id is None:
        type_id = getattr(node, "_type", None)
    return facts.types[type_id]["k"] if type_id is not None else "unknown"


def _reduce_masked_recurrences(tree: ast.Module, table: symbols.SymbolTable,
                               facts: infer.TypeFacts) -> None:
    """Reduce a local string-loop accumulator when only its low bits escape."""
    def binding(node: ast.AST) -> Optional[int]:
        return getattr(node, "_binding", None) if isinstance(node, ast.Name) else None

    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef):
            continue
        body = fn.body[1:] if ast.get_docstring(fn, clean=False) is not None else fn.body
        if len(body) != 3:
            continue
        seed, loop, result = body
        if (not isinstance(seed, ast.Assign) or len(seed.targets) != 1
                or not isinstance(loop, ast.For) or loop.orelse or len(loop.body) != 1
                or not isinstance(result, ast.Return) or not isinstance(result.value, ast.BinOp)
                or not isinstance(result.value.op, ast.BitAnd)):
            continue
        target, character = binding(seed.targets[0]), binding(loop.target)
        mask, initial, change = result.value.right, seed.value, loop.body[0]
        if (target is None or character is None or target == character
                or table.bindings[target].captured or table.bindings[target].declared_global
                or table.bindings[target].declared_nonlocal or binding(result.value.left) != target
                or not isinstance(mask, ast.Constant) or type(mask.value) is not int
                or not 0 < mask.value <= 0xFFFFFFFF or mask.value & (mask.value + 1)
                or not isinstance(initial, ast.Constant) or type(initial.value) is not int
                or not 0 <= initial.value <= mask.value
                or not isinstance(loop.iter, ast.Name) or binding(loop.iter) in (target, character)
                or _truth_kind(loop.iter, facts) != "str"
                or not isinstance(change, ast.Assign) or len(change.targets) != 1
                or binding(change.targets[0]) != target):
            continue

        def maximum(expr: ast.expr) -> Optional[int]:
            if binding(expr) == target:
                return mask.value
            if isinstance(expr, ast.Constant) and type(expr.value) is int:
                return expr.value if 0 <= expr.value < 1 << 63 else None
            if (isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name)
                    and expr.func.id == "ord" and binding(expr.func) is None
                    and not expr.keywords and len(expr.args) == 1
                    and binding(expr.args[0]) == character):
                return 0x10FFFF
            if not isinstance(expr, ast.BinOp):
                return None
            left, right = maximum(expr.left), maximum(expr.right)
            if left is None or right is None:
                return None
            if isinstance(expr.op, ast.Add):
                bound = left + right
            elif isinstance(expr.op, ast.Mult):
                bound = left * right
            elif (isinstance(expr.op, ast.LShift) and isinstance(expr.right, ast.Constant)
                  and right < 63):
                bound = left << right
            else:
                return None
            return bound if bound < 1 << 63 else None

        if maximum(change.value) is not None:
            # The admitted operations preserve congruence modulo mask + 1.
            # The local accumulator has no observer before the masked return.
            bits = ast.copy_location(ast.Constant(value=mask.value), change.value)
            change.value = ast.copy_location(ast.BinOp(left=change.value, op=ast.BitAnd(),
                                                       right=bits), change.value)


def _literal_scalar(node: ast.expr) -> Optional[ast.Constant]:
    """Recover exact builtin values without evaluating source expressions."""
    if isinstance(node, ast.Constant) and type(node.value) in (type(None), bool, int, float, str):
        return node
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        operand = _literal_scalar(node.operand)
        if operand is not None and type(operand.value) in (int, float):
            value = -operand.value if isinstance(node.op, ast.USub) else operand.value
            return ast.copy_location(ast.Constant(value=value), node)
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "float" and getattr(node.func, "_binding", None) is None
            and len(node.args) == 1 and not node.keywords
            and isinstance(node.args[0], ast.Constant) and type(node.args[0].value) is str):
        try:
            value = float(node.args[0].value)
        except ValueError:
            return None
        return ast.copy_location(ast.Constant(value=value), node)
    return None


def _literal_text_value(node: ast.expr) -> Optional[ast.Constant]:
    if isinstance(node, ast.Constant) and type(node.value) is bytes:
        return node
    scalar = _literal_scalar(node)
    if scalar is not None:
        return scalar
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "set" and getattr(node.func, "_binding", None) is None
            and not node.args and not node.keywords):
        value = set()
    elif isinstance(node, ast.Dict):
        if any(key is None for key in node.keys):
            return None
        keys = [_literal_text_value(key) for key in node.keys]
        values = [_literal_text_value(item) for item in node.values]
        if any(key is None for key in keys) or any(item is None for item in values):
            return None
        try:
            value = {key.value: item.value for key, item in zip(keys, values)}
        except TypeError:
            return None
    elif isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        members = [_literal_text_value(item) for item in node.elts]
        if any(item is None for item in members):
            return None
        items = [item.value for item in members]
        if isinstance(node, ast.Set):
            # A pair that collapses to one member has no ordering ambiguity,
            # including mixed numeric equality (1 == 1.0, False == 0).
            # Keep two distinct members only for small, unseeded integer hashes.
            try:
                value = set(items)
            except TypeError:
                return None
            if len(items) > 2 or (len(value) > 1 and not all(
                    type(item) in (int, bool) and abs(item) < (1 << 31) - 1 for item in items)):
                return None
        else:
            value = tuple(items) if isinstance(node, ast.Tuple) else items
    else:
        return None
    return ast.copy_location(ast.Constant(value=value), node)


def _literal_format_text(node: ast.Call) -> Optional[str]:
    """Format exact built-in literal inputs, never evaluating user code."""
    args = [_literal_text_value(arg) for arg in node.args]
    kwargs = [(kw.arg, _literal_text_value(kw.value)) for kw in node.keywords]
    if (any(arg is None for arg in args) or any(k is None or v is None for k, v in kwargs)
            or len({k for k, _ in kwargs}) != len(kwargs)):
        return None
    try:
        return node.func.value.value.format(*(arg.value for arg in args),
                                            **{k: v.value for k, v in kwargs})
    except (AttributeError, IndexError, KeyError, OverflowError, TypeError, ValueError):
        return None


def _lower_literal_text(tree: ast.Module, table: Optional[symbols.SymbolTable],
                        closed_file: bool) -> None:
    """Precompute CPython text for exact values in text-only contexts."""
    if table is None or table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    boolean_bindings = set()
    if closed_file:
        for stmt in nodes:
            if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Name)
                    and isinstance(stmt.value, ast.Constant) and type(stmt.value.value) is bool):
                binding = getattr(stmt.targets[0], "_binding", None)
                if binding is not None:
                    origin = table.bindings[binding]
                    if (len(origin.sites) == 1 and not origin.rebound and not origin.is_param
                            and not origin.declared_global and not origin.declared_nonlocal):
                        boolean_bindings.add(binding)

    def boolean_text(node: ast.expr) -> ast.expr:
        if (isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not)
                or isinstance(node, ast.Name) and getattr(node, "_binding", None) in boolean_bindings):
            form = ast.IfExp(test=node, body=ast.Constant(value="True"), orelse=ast.Constant(value="False"))
            return ast.copy_location(form, node)
        return node

    def text(node: ast.expr, for_str: bool) -> ast.expr:
        literal = _literal_text_value(node)
        if literal is None:
            return node
        value = literal.value
        # A large JSON integer can reach the V backend as an f64. Even the
        # negative 32-bit minimum has an out-of-range positive AST operand.
        if (type(value) in (float, bytes, list, tuple, dict, set)
                or type(value) is int and abs(value) >= 1 << 31
                or for_str and (value is None or type(value) is bool)):
            try:
                rendered = str(value)
            except ValueError:
                return node
            return ast.copy_location(ast.Constant(value=rendered), node)
        return node

    class Lower:
        def visit_FormattedValue(self, node: ast.FormattedValue) -> ast.AST:
            if node.format_spec is not None and node.format_spec.values:
                return node
            literal = _literal_text_value(node.value)
            if literal is None:
                converted = boolean_text(node.value)
                if converted is not node.value:
                    node.value = converted
                    node.conversion = -1
                return node
            value = literal.value
            if node.conversion in (-1, ord("s")) and type(value) in (str, int):
                if type(value) is str or abs(value) < 1 << 31:
                    return node
            render = {ord("r"): repr, ord("a"): ascii}.get(node.conversion, str)
            try:
                return ast.copy_location(ast.Constant(value=render(value)), node)
            except ValueError:
                return node

        def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
            if isinstance(node.op, ast.Pow):
                left, right = _literal_scalar(node.left), _literal_scalar(node.right)
                if (left is not None and right is not None and type(left.value) is int
                        and type(right.value) is int and 0 <= right.value <= 4096
                        and left.value.bit_length() * right.value <= 4096):
                    value = left.value ** right.value
                    if not -(1 << 63) <= value < 1 << 63:
                        return ast.copy_location(ast.Constant(value=value), node)
                return node
            if (not isinstance(node.op, ast.Mod) or not isinstance(node.left, ast.Constant)
                    or type(node.left.value) is not str):
                return node
            template = node.left.value
            # Constant arguments make all %-format directives safe to evaluate,
            # including width, precision, mapping, and Python repr conversions.
            argument = _literal_text_value(node.right)
            if argument is None:
                return node
            try:
                return ast.copy_location(ast.Constant(value=template % argument.value), node)
            except (KeyError, TypeError, ValueError, OverflowError):
                return node

        def visit_Call(self, node: ast.Call) -> ast.AST:
            if (isinstance(node.func, ast.Attribute) and node.func.attr == "format"
                    and isinstance(node.func.value, ast.Constant) and type(node.func.value.value) is str):
                rendered = _literal_format_text(node)
                return (ast.copy_location(ast.Constant(value=rendered), node)
                        if rendered is not None else node)
            if not isinstance(node.func, ast.Name) or getattr(node.func, "_binding", None) is not None:
                return node
            if node.func.id == "round" and len(node.args) in (1, 2) and not node.keywords:
                args = [_literal_scalar(arg) for arg in node.args]
                if (args[0] is not None and type(args[0].value) in (int, float, bool)
                        and (len(args) == 1 or args[1] is not None
                             and type(args[1].value) in (int, bool, type(None)))):
                    try:
                        value = round(args[0].value, args[1].value if len(args) == 2 else None)
                    except (OverflowError, ValueError):
                        return node
                    return ast.copy_location(ast.Constant(value=value), node)
            if node.func.id == "print":
                node.args = [text(arg, False) for arg in node.args]
            elif node.func.id == "str" and len(node.args) == 1 and not node.keywords:
                arg = node.args[0]
                converted = text(arg, True)
                if converted is arg:
                    converted = boolean_text(arg)
                if converted is not arg:
                    return ast.copy_location(converted, node)
            return node

    # Process children first without adding recursion frames for long arithmetic chains.
    lower = Lower()
    replacements: Dict[ast.AST, ast.AST] = {}
    for node in reversed(nodes):
        for field_name, child in ast.iter_fields(node):
            if isinstance(child, ast.AST) and child in replacements:
                setattr(node, field_name, replacements[child])
            elif isinstance(child, list):
                for index, item in enumerate(child):
                    if isinstance(item, ast.AST) and item in replacements:
                        child[index] = replacements[item]
        if isinstance(node, ast.Call):
            converted = lower.visit_Call(node)
        elif isinstance(node, ast.FormattedValue):
            converted = lower.visit_FormattedValue(node)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Mod, ast.Pow)):
            converted = lower.visit_BinOp(node)
        elif (isinstance(node, ast.UnaryOp) and isinstance(node.operand, ast.Constant)
              and type(node.operand.value) is int and node.operand.value >= 1 << 63):
            converted = _literal_scalar(node) or node
        else:
            continue
        if converted is not node:
            replacements[node] = converted


def _expand_bool_calls(tree: ast.Module) -> None:
    """The builtin bool(x) is exactly not not x, including its one truth evaluation."""
    class Lower(ast.NodeTransformer):
        def visit_Call(self, node: ast.Call) -> ast.AST:
            self.generic_visit(node)
            if (isinstance(node.func, ast.Name) and node.func.id == "bool"
                    and getattr(node.func, "_binding", None) is None
                    and len(node.args) == 1 and not node.keywords
                    and not isinstance(node.args[0], ast.Starred)):
                inner = ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=node.args[0]), node)
                return ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=inner), node)
            return node
    Lower().visit(tree)


def _lower_optional_text_calls(tree: ast.Module, table: Optional[symbols.SymbolTable],
                               facts: Optional[infer.TypeFacts]) -> None:
    """A runtime call that gives text or None (`os.environ.get(name)`), used where Python
    asks for its truth or chooses with `or`: `if call:` becomes `pyrt.has_text(call)`,
    `call or "text"` becomes `pyrt.text_or(call, "text")` and `call or other_call` becomes
    `pyrt.first_text(call, other_call)`. The call runs once. The right side of an `or` runs
    whether or not it is needed, so it is taken only when it is a constant, a name, or
    another runtime call that cannot fail."""
    if table is None or facts is None or any(b.name == "pyrt" for b in table.bindings):
        return
    api = _runtime_api()

    def optional_text(node: ast.AST) -> bool:
        entry = api.get(getattr(node, "_api", "")) if isinstance(node, ast.Call) else None
        return bool(entry) and entry.get("returns") == "str | None" and not entry.get("raises")

    def helper(name: str, args: List[ast.expr], like: ast.AST) -> ast.expr:
        call = _runtime_call(name, args, like)
        call._dynamic = False
        return call

    def text(node: ast.expr) -> bool:
        if not (isinstance(node, (ast.Constant, ast.Name))
                or isinstance(node, ast.Call) and getattr(node, "_api", "")
                and not api.get(node._api, {}).get("raises")):
            return False
        return _truth_kind(node, facts) == "str"

    tested = set()

    def mark(node: ast.expr) -> None:
        tested.add(id(node))
        if isinstance(node, ast.BoolOp):
            for value in node.values:
                mark(value)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            mark(node.operand)

    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.IfExp, ast.Assert)):
            mark(node.test)
        elif isinstance(node, ast.comprehension):
            for condition in node.ifs:
                mark(condition)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            mark(node.operand)

    class Lower(ast.NodeTransformer):
        def visit_Call(self, node: ast.Call) -> ast.AST:
            was_tested = id(node) in tested
            self.generic_visit(node)
            if was_tested and optional_text(node):
                return helper("has_text", [node], node)
            return node

        def visit_BoolOp(self, node: ast.BoolOp) -> ast.AST:
            was_tested = id(node) in tested
            self.generic_visit(node)
            if was_tested or not isinstance(node.op, ast.Or) or not optional_text(node.values[0]):
                return node
            if not all(optional_text(v) or text(v) for v in node.values[1:]):
                return node
            result = node.values[0]
            is_text = False
            for value in node.values[1:]:
                if is_text:
                    return node  # text first: `_choose_boolop_values` has that form
                if optional_text(value):
                    result = helper("first_text", [result, value], node)
                else:
                    result = helper("text_or", [result, value], node)
                    is_text = True
                    for name in ("_type", "_assumed"):
                        if hasattr(value, name):
                            setattr(result, name, getattr(value, name))
            return result

    try:
        Lower().visit(tree)
    except RecursionError:
        pass


def _choose_boolop_values(tree: ast.Module, facts: Optional[infer.TypeFacts]) -> None:
    """`a or b` and `a and b` used for their value, not as a condition, become the choice
    Python makes: `a if a else b` and `b if a else a` (`name = given or "default"`). V's
    `||` and `&&` take and give bool only. Done when every operand has the same known
    str, int, float, list or dict type and each one but the last is a plain name or an attribute
    of one, so that reading it twice is safe; `_state_truth_tests` then states the test."""
    if facts is None:
        return
    tested = set()

    def mark(node: ast.expr) -> None:
        if isinstance(node, ast.BoolOp):
            tested.add(id(node))
            for value in node.values:
                mark(value)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            mark(node.operand)

    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.IfExp, ast.Assert)):
            mark(node.test)
        elif isinstance(node, ast.comprehension):
            for condition in node.ifs:
                mark(condition)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            mark(node.operand)

    def empty(node: ast.expr) -> bool:
        return (isinstance(node, ast.List) and not node.elts
                or isinstance(node, ast.Dict) and not node.keys)

    def annotation(type_id: int) -> "Optional[str]":
        item = facts.types[type_id]
        if item["k"] in ("dynamic", "unknown"):
            return "Any"
        if item["k"] == "list":
            inner = annotation(item["elem"])
            return f"list[{inner}]" if inner else None
        if item["k"] == "dict":
            key, value = annotation(item["key"]), annotation(item["value"])
            return f"dict[{key}, {value}]" if key in ("str", "int") and value else None
        return _annotation_for_type(facts.types, type_id)

    def spelled(node: ast.expr, or_none: bool = False) -> Optional[str]:
        if isinstance(node, ast.Constant) and type(node.value) is float:
            return "float"
        type_id = getattr(node, "_represented", getattr(node, "_assumed", None))
        if type_id is None:
            type_id = getattr(node, "_type", None)
        if type_id is not None and or_none and facts.types[type_id]["k"] == "union":
            # `T | None`: the T
            members = [m for m in facts.types[type_id]["members"]
                       if facts.types[m]["k"] != "none"]
            if len(members) == 1 and len(facts.types[type_id]["members"]) == 2:
                type_id = members[0]
        if type_id is None or facts.types[type_id]["k"] not in ("str", "int", "float", "list", "dict"):
            return None
        return annotation(type_id)

    def plain(node: ast.expr) -> bool:
        return (isinstance(node, (ast.Name, ast.Constant))
                or isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub))
                and isinstance(node.operand, ast.Constant) and type(node.operand.value) in (int, float)
                or isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name))

    class Choose(ast.NodeTransformer):
        def visit_BoolOp(self, node: ast.BoolOp) -> ast.AST:
            self.generic_visit(node)
            values: list[ast.expr] = []
            for i, value in enumerate(node.values):
                if isinstance(value, ast.Constant) and not isinstance(value.value, float):
                    stops = bool(value.value) == isinstance(node.op, ast.Or)
                    if stops:
                        values.append(value)
                        break
                    if i < len(node.values) - 1:
                        continue
                values.append(value)
            if len(values) == 1:
                # A bare integral float loses its type in json2; keep the typed
                # choice instead of introducing such a literal as the result.
                if isinstance(values[0], ast.Constant) and isinstance(values[0].value, float):
                    return node
                return values[0]
            node.values = values
            if id(node) in tested:
                return node
            kinds = {spelled(value) for value in node.values if not empty(value)}
            if isinstance(node.op, ast.Or) and (len(kinds) != 1 or None in kinds):
                # `given or "default"` where the earlier values may be None: the last one,
                # which is not, decides the type
                kinds = {spelled(value, or_none=True) for value in node.values[:-1]
                         if not empty(value)}
                if not empty(node.values[-1]):
                    kinds.add(spelled(node.values[-1]))
            if len(kinds) != 1 or None in kinds or not all(plain(v) for v in node.values[:-1]):
                return node
            text = next(iter(kinds))
            for value in node.values:
                if empty(value):
                    if (isinstance(value, ast.List) and not text.startswith("list[")
                            or isinstance(value, ast.Dict) and not text.startswith("dict[")):
                        return node
                    value._runtime_annotation = text
            result = node.values[-1]
            for value in reversed(node.values[:-1]):
                again = copy.deepcopy(value)
                if isinstance(node.op, ast.Or):
                    result = ast.IfExp(test=value, body=again, orelse=result)
                else:
                    result = ast.IfExp(test=value, body=result, orelse=again)
                ast.copy_location(result, node)
                for name in ("_type", "_assumed"):
                    if hasattr(node.values[-1], name):
                        setattr(result, name, getattr(node.values[-1], name))
            return result

    try:
        Choose().visit(tree)
    except RecursionError:
        pass


def _state_truth_tests(tree: ast.Module, table: Optional[symbols.SymbolTable],
                       facts: Optional[infer.TypeFacts]) -> None:
    """Write the test Python makes when a str, number or container is used as a condition:
    `if name:` becomes `if name != "":`, `if not items:` becomes `if not len(items) > 0:`.
    V conditions are bool only. Dynamic storage is left for runtime truth lowering."""
    if table is None or facts is None:
        return
    context = AnalysisContext(table=table, facts=facts)
    native_maps = {getattr(n.target, "_binding", None) for n in ast.walk(tree)
                   if isinstance(n, ast.AnnAssign) and context.native_map_annotation(n)}
    runtime_available = not any(b.name == "pyrt" for b in table.bindings)
    optional_dynamic = set()
    for declaration in ast.walk(tree):
        annotation = (declaration.annotation if isinstance(declaration, (ast.arg, ast.AnnAssign))
                      else None)
        target = declaration.target if isinstance(declaration, ast.AnnAssign) else declaration
        if annotation is not None and isinstance(target, (ast.arg, ast.Name)):
            text = _unparse_expr(annotation).replace("typing.", "").replace(" ", "")
            if text in ("Optional[Any]", "Any|None", "None|Any",
                        "Optional[object]", "object|None", "None|object"):
                optional_dynamic.add(getattr(target, "_binding", None))
    # These APIs return Python lists as well as native V arrays. Iterator APIs
    # such as re.finditer also emit arrays, but their Python truth is always true.
    list_apis = {"sqlite3.Cursor.fetchall", "sqlite3.Cursor.fetchmany",
                 "re.findall", "re.Pattern.findall", "re.split", "re.Pattern.split"}
    list_assignments: dict[int, list[ast.expr]] = {}
    for stmt in ast.walk(tree):
        target = (stmt.targets[0] if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                  else stmt.target if isinstance(stmt, ast.AnnAssign) else None)
        binding = getattr(target, "_binding", None) if isinstance(target, ast.Name) else None
        if binding is not None and stmt.value is not None:
            list_assignments.setdefault(binding, []).append(stmt.value)
    list_bindings = {b for b, values in list_assignments.items()
                     if len(table.bindings[b].sites) == len(values)
                     and all(isinstance(value, ast.Call) and getattr(value, "_api", "") in list_apis
                             for value in values)}

    def runtime_list(node: ast.expr) -> bool:
        return (isinstance(node, ast.Call) and getattr(node, "_api", "") in list_apis
                or isinstance(node, ast.Name) and getattr(node, "_binding", None) in list_bindings)

    len_is_builtin = not any(b.name == "len" for b in table.bindings)
    # Classes whose instances can be false: they define their own truth or length.
    falsy_classes = {cls.name for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)
                     and any(isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
                             and m.name in ("__bool__", "__len__") for m in cls.body)}
    paths = _stable_import_paths(tree, table)
    local_hooks = {}
    for cls in ast.walk(tree):
        if not isinstance(cls, ast.ClassDef):
            continue
        # Inheritance, metaclasses, and unknown decorators may supply truth hooks.
        if any(_qualified_import(d.func if isinstance(d, ast.Call) else d, paths)
               != "dataclasses.dataclass" for d in cls.decorator_list):
            continue
        if cls.keywords or (cls.bases and not (
                len(cls.bases) == 1 and isinstance(cls.bases[0], ast.Name)
                and cls.bases[0].id == "object")):
            continue
        if any(isinstance(stmt, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id in ("__bool__", "__len__")
                       for t in stmt.targets)
               or isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name)
               and stmt.target.id in ("__bool__", "__len__")
               or isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef))
               and stmt.name in ("__bool__", "__len__") and stmt.decorator_list
               for stmt in cls.body):
            continue
        methods = {m.name for m in cls.body
                   if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
        hook = "bool" if "__bool__" in methods else "len" if "__len__" in methods else "always"
        local_hooks[getattr(cls, "_binding", None)] = hook
    local_hooks.pop(None, None)

    def local_truth_hook(node: ast.expr) -> str:
        type_id = getattr(node, "_represented", getattr(node, "_assumed", None))
        if type_id is None:
            type_id = getattr(node, "_type", None)
        if type_id is None or facts.types[type_id]["k"] != "instance":
            return ""
        return local_hooks.get(facts.types[type_id].get("class_binding"), "")


    def optional_instance(node: ast.expr) -> bool:
        """An optional local instance without truth hooks, Path or SQLite handle:
        these instances are always true, so their optional truth is `is not None`."""
        type_id = getattr(node, "_represented", getattr(node, "_assumed", None))
        if type_id is None:
            type_id = getattr(node, "_type", None)
        if type_id is None or facts.types[type_id]["k"] != "union":
            return False
        members = [facts.types[m] for m in facts.types[type_id]["members"]]
        others = [m for m in members if m["k"] != "none"]
        return (len(members) == 2 and len(others) == 1 and others[0]["k"] == "instance"
                and (others[0].get("name") in (
                    "pathlib.Path", "sqlite3.Connection", "sqlite3.Cursor")
                     or others[0].get("class_binding") is not None
                     and others[0].get("name") not in falsy_classes))

    def reference(node: ast.AST) -> bool:
        # a name or a chain of attributes of one: reading it twice reads the same value
        while isinstance(node, ast.Attribute):
            node = node.value
        return isinstance(node, ast.Name)

    # Fields a class of this file declares in its body as `Optional[T]` or `T | None`
    # with a plain T, by the class's binding: a dataclass states its fields there.
    plain_names = {"str": "str", "int": "int", "float": "float", "bool": "bool",
                   "list": "list", "dict": "dict", "set": "set", "List": "list",
                   "Dict": "dict", "Set": "set"}
    optional_fields: Dict[Tuple[int, str], str] = {}
    native_fields: Dict[Tuple[int, str], str] = {}
    for cls in ast.walk(tree):
        if not isinstance(cls, ast.ClassDef) or getattr(cls, "_binding", None) is None:
            continue
        for stmt in cls.body:
            if not (isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name)):
                continue
            text = _unparse_expr(stmt.annotation).replace("typing.", "")
            key = (cls._binding, stmt.target.id)
            if cls._binding in local_hooks and text in ("int", "u64", "float", "bool", "str"):
                native_fields[key] = "int" if text == "u64" else text
            inner = ""
            if text.startswith("Optional[") and text.endswith("]"):
                inner = text[9:-1]
            elif text.endswith(" | None"):
                inner = text[:-7]
            elif text.startswith("None | "):
                inner = text[7:]
            head = inner.split("[", 1)[0]
            if head in plain_names and "|" not in inner:
                optional_fields[key] = plain_names[head]

    def declared_field(node: ast.expr, annotations: Dict[Tuple[int, str], str]) -> str:
        if not isinstance(node, ast.Attribute):
            return ""
        owner = getattr(node.value, "_assumed", None)
        if owner is None:
            owner = getattr(node.value, "_type", None)
        if owner is None or facts.types[owner]["k"] != "instance":
            return ""
        return annotations.get((facts.types[owner].get("class_binding"), node.attr), "")

    def declared_optional_field(node: ast.expr) -> str:
        kind = declared_field(node, optional_fields)
        return kind if kind in ("str", "int", "float", "bool") or len_is_builtin else ""

    def optional_plain(node: ast.expr) -> str:
        """The kind of the other member when the value is None or one plain type (str, int,
        float, bool or a sized container) and is a plain reference; else an empty string."""
        if not reference(node):
            return ""
        if (runtime_available and isinstance(node, ast.Name)
                and getattr(node, "_binding", None) in optional_dynamic):
            return "dynamic"
        represented = getattr(node, "_represented", None)
        if (represented is not None and facts.types[represented]["k"] in
                ("dynamic", "str", "int", "float", "bool") + _SIZED_KINDS):
            return declared_optional_field(node)
        # Either layer may show it: where a branch looks unreachable to the annotated
        # layer, the evidence layer still has the declared union.
        for layer in ("_represented", "_assumed", "_type"):
            type_id = getattr(node, layer, None)
            if type_id is None or facts.types[type_id]["k"] != "union":
                continue
            members = [facts.types[m] for m in facts.types[type_id]["members"]]
            others = [m["k"] for m in members if m["k"] != "none"]
            if len(members) != 2 or len(others) != 1:
                return ""
            kind = others[0]
            if (kind in ("str", "int", "float", "bool")
                    or kind == "dynamic" and runtime_available
                    or kind in _SIZED_KINDS and len_is_builtin):
                return kind
            return ""
        return declared_optional_field(node)

    def native_always_true(node: ast.expr) -> bool:
        type_id = getattr(node, "_represented", getattr(node, "_assumed", None))
        if type_id is None:
            type_id = getattr(node, "_type", None)
        if type_id is None:
            return False
        item = facts.types[type_id]
        return (item["k"] == "callable" or item["k"] == "instance"
                and (item.get("name") in ("pathlib.Path", "sqlite3.Connection", "sqlite3.Cursor", "re.Match")
                     or local_truth_hook(node) == "always"))

    def stated(node: ast.expr) -> ast.expr:
        hook = local_truth_hook(node)
        if hook in ("bool", "len"):
            method = ast.copy_location(
                ast.Call(func=ast.Attribute(value=node,
                                            attr="to_bool" if hook == "bool" else "len",
                                            ctx=ast.Load()), args=[], keywords=[]), node)
            if hook == "bool":
                return method
            return _runtime_call("truth_length", [method], node)
        if (isinstance(node, ast.Constant) and node.value is None
                or isinstance(node, (ast.List, ast.Tuple)) and not node.elts):
            return ast.copy_location(ast.Constant(value=False), node)
        if isinstance(node, ast.BoolOp):
            node.values = [stated(v) for v in node.values]
            return node
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            node.operand = stated(node.operand)
            return node
        if runtime_available and native_always_true(node):
            return _runtime_call("instance_truth", [node], node)
        plain = optional_plain(node)
        field_kind = declared_field(node, native_fields)
        represented = getattr(node, "_represented", None)
        if (represented is not None and facts.types[represented]["k"] == "dynamic"
                and not runtime_list(node)
                and not plain
                and not field_kind
                and not any(isinstance(n, ast.Name) and getattr(n, "_binding", None) in native_maps
                            for n in ast.walk(node))):
            return node
        if isinstance(node, ast.Call):
            type_id = getattr(node, "_represented", getattr(node, "_assumed", None))
            members = ({facts.types[m]["k"] for m in facts.types[type_id]["members"]}
                       if type_id is not None and facts.types[type_id]["k"] == "union"
                       and len(facts.types[type_id]["members"]) == 2 else set())
            scalars = {"int", "float", "bool", "str"} | ({"list", "dict"} if len_is_builtin else set())
            if "none" in members and members & scalars and (
                    not getattr(tree, "_owner_copies", False) or runtime_available and members == {"str", "none"}):
                # a call that gives None or a number, str, list or dict: the backend reads the Option once,
                # None as the type's false value, `(f() or { '' }) != ''`
                other = ast.Constant(value=(members - {"none"}).pop())  # its kind, for a V type not resolved
                test = ast.Call(func=ast.Name(id="optional_truth", ctx=ast.Load()), args=[node, other], keywords=[])
                test = ast.fix_missing_locations(ast.copy_location(test, node))
                test._api, test._dynamic, test._runtime_annotation = "__py2v__.optional_truth", False, "bool"
                return test
        if plain:
            # `value` that may be None or a str, number or container: not None, and then
            # the test of that type. V narrows the option within the one condition.
            present = ast.Compare(left=node, ops=[ast.IsNot()],
                                  comparators=[ast.Constant(value=None)])
            again = copy.deepcopy(node)
            if plain == "str":
                rest: ast.expr = ast.Compare(left=again, ops=[ast.NotEq()],
                                             comparators=[ast.Constant(value="")])
            elif plain in ("int", "float"):
                rest = ast.Compare(left=again, ops=[ast.NotEq()],
                                   comparators=[ast.Constant(value=0 if plain == "int" else 0.0)])
            elif plain == "bool":
                rest = again
            elif plain == "dynamic":
                rest = _runtime_call("truth", [again], node)
            else:
                size = ast.Call(func=ast.Name(id="len", ctx=ast.Load()), args=[again], keywords=[])
                rest = ast.Compare(left=size, ops=[ast.Gt()], comparators=[ast.Constant(value=0)])
            both = ast.BoolOp(op=ast.And(), values=[present, rest])
            for part in ast.walk(both):
                if not hasattr(part, "lineno"):
                    ast.copy_location(part, node)
            return both
        storage_kind = facts.types[represented]["k"] if represented is not None else ""
        kind = ("list" if runtime_list(node)
                else storage_kind if storage_kind in ("str", "int", "float", "bool") + _SIZED_KINDS
                else field_kind or _truth_kind(node, facts))
        if optional_instance(node):
            new: ast.expr = ast.Compare(left=node, ops=[ast.IsNot()],
                                        comparators=[ast.Constant(value=None)])
        elif kind == "str":
            new = ast.Compare(left=node, ops=[ast.NotEq()],
                              comparators=[ast.Constant(value="")])
        elif kind == "int":
            new = ast.Compare(left=node, ops=[ast.NotEq()], comparators=[ast.Constant(value=0)])
            new._truth_test = True
        elif kind == "float":
            new = ast.Compare(left=node, ops=[ast.NotEq()],
                              comparators=[ast.Constant(value=0.0)])
        elif kind in _SIZED_KINDS and len_is_builtin:
            size = ast.Call(func=ast.Name(id="len", ctx=ast.Load()), args=[node], keywords=[])
            new = ast.Compare(left=size, ops=[ast.Gt()], comparators=[ast.Constant(value=0)])
        else:
            return node
        for part in ast.walk(new):
            if part is not node and not hasattr(part, "lineno"):
                ast.copy_location(part, node)
        return new

    def has_walrus(node: ast.expr) -> bool:
        return any(isinstance(n, ast.NamedExpr) for n in ast.walk(node))

    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.IfExp, ast.Assert)):
            if not has_walrus(node.test):
                node.test = stated(node.test)
        elif isinstance(node, ast.comprehension):
            node.ifs = [c if has_walrus(c) else stated(c) for c in node.ifs]
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            # `not value` tests its operand wherever it stands
            if not has_walrus(node.operand):
                node.operand = stated(node.operand)


def _iterate_string_characters(tree: ast.Module, facts: Optional[infer.TypeFacts]) -> None:
    """A loop or comprehension over a str visits its characters as strs. V iterates a string
    by byte, so the iterable becomes `s.split("")`, which the backend emits as it stands and
    which in V is the list of the string's characters. (Python itself refuses an empty
    separator; the form exists only between this pass and the backend.)"""
    if facts is None:
        return

    def characters(iterable: ast.expr) -> ast.expr:
        if _truth_kind(iterable, facts) != "str":
            return iterable
        new = ast.Call(func=ast.Attribute(value=iterable, attr="split", ctx=ast.Load()),
                       args=[ast.Constant(value="")], keywords=[])
        for part in ast.walk(new):
            if part is not iterable and not hasattr(part, "lineno"):
                ast.copy_location(part, iterable)
        return new

    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "list" and getattr(node.func, "_binding", None) is None
                and len(node.args) == 1 and not node.keywords):
            converted = characters(node.args[0])
            if converted is not node.args[0]:
                assert isinstance(converted, ast.Call)
                node.func, node.args = converted.func, converted.args
        if isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
            iterable = node.iter
            if (isinstance(iterable, ast.Call) and isinstance(iterable.func, ast.Name)
                    and iterable.func.id == "enumerate"
                    and getattr(iterable.func, "_binding", None) is None and iterable.args):
                iterable.args[0] = characters(iterable.args[0])
            node.iter = characters(iterable)



def _cache_indexed_string_loops(tree: ast.Module, facts: Optional[infer.TypeFacts]) -> None:
    """Decode an unchanged string once for range(len(s)) indexing loops.

    V's native string index is a byte; decoding runes for each s[i] is quadratic.
    Restrict caching to a loop with simple, side-effect-free index operations so
    no rebind of s can make the cached characters stale.
    """
    if facts is None:
        return
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    counter = 0

    def transform(block: List[ast.stmt]) -> List[ast.stmt]:
        nonlocal counter
        out = []
        for stmt in block:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                                 ast.For, ast.While, ast.If, ast.With, ast.Try)):
                for field_name in ("body", "orelse", "finalbody"):
                    nested = getattr(stmt, field_name, None)
                    if isinstance(nested, list):
                        setattr(stmt, field_name, transform(nested))
            if not isinstance(stmt, ast.For) or not isinstance(stmt.target, ast.Name):
                out.append(stmt)
                continue
            iterator = stmt.iter
            if (not isinstance(iterator, ast.Call) or not isinstance(iterator.func, ast.Name)
                    or iterator.func.id != "range"
                    or getattr(iterator.func, "_binding", None) is not None
                    or len(iterator.args) != 1 or iterator.keywords):
                out.append(stmt)
                continue
            count = iterator.args[0]
            if (not isinstance(count, ast.Call) or not isinstance(count.func, ast.Name)
                    or count.func.id != "len" or getattr(count.func, "_binding", None) is not None
                    or len(count.args) != 1 or count.keywords
                    or not isinstance(count.args[0], ast.Name)):
                out.append(stmt)
                continue
            original = count.args[0]
            if _truth_kind(original, facts) != "str":
                out.append(stmt)
                continue
            target = stmt.target.id
            string_name = original.id
            parts = [part for body_stmt in stmt.body for part in ast.walk(body_stmt)]
            # Only primitive accumulation and expression statements can use
            # the snapshot. A user-defined __iadd__, attribute access, or
            # another subscript may mutate a global string indirectly.
            if (any(not isinstance(body_stmt, (ast.AugAssign, ast.Expr, ast.Pass))
                    for body_stmt in stmt.body)
                    or any(isinstance(body_stmt, ast.AugAssign)
                           and (not isinstance(body_stmt.target, ast.Name)
                                or _truth_kind(body_stmt.target, facts)
                                not in ("int", "float"))
                           for body_stmt in stmt.body)):
                out.append(stmt)
                continue
            if any(isinstance(part, (ast.Attribute, ast.ListComp, ast.SetComp,
                                     ast.DictComp, ast.GeneratorExp, ast.BinOp,
                                     ast.Compare, ast.Yield, ast.YieldFrom,
                                     ast.Await, ast.Raise, ast.Return))
                   for part in parts):
                out.append(stmt)
                continue
            # No nested control flow, rebinding, or unproved function calls.
            if any(isinstance(part, (ast.For, ast.While, ast.If, ast.With, ast.Try,
                                     ast.FunctionDef, ast.AsyncFunctionDef,
                                     ast.Lambda, ast.NamedExpr, ast.Delete))
                   for part in parts):
                out.append(stmt)
                continue
            if any(isinstance(part, ast.Name) and part.id in (target, string_name)
                   and isinstance(part.ctx, (ast.Store, ast.Del)) for part in parts):
                out.append(stmt)
                continue
            if any(isinstance(part, ast.Call)
                   and (not isinstance(part.func, ast.Name)
                        or part.func.id != "ord"
                        or getattr(part.func, "_binding", None) is not None
                        or len(part.args) != 1 or part.keywords
                        or not isinstance(part.args[0], ast.Subscript)
                        or not isinstance(part.args[0].value, ast.Name)
                        or part.args[0].value.id != string_name
                        or not isinstance(part.args[0].slice, ast.Name)
                        or part.args[0].slice.id != target)
                   for part in parts):
                out.append(stmt)
                continue
            if any(isinstance(part, ast.Subscript)
                   and (not isinstance(part.value, ast.Name)
                        or part.value.id != string_name
                        or not isinstance(part.slice, ast.Name)
                        or part.slice.id != target)
                   for part in parts):
                out.append(stmt)
                continue
            accesses = [part for part in parts if isinstance(part, ast.Subscript)
                        and isinstance(part.value, ast.Name)
                        and part.value.id == string_name
                        and isinstance(part.slice, ast.Name) and part.slice.id == target]
            if not accesses:
                out.append(stmt)
                continue
            counter += 1
            cache = f"py2v_cached_chars_{counter}"
            while cache in used:
                counter += 1
                cache = f"py2v_cached_chars_{counter}"
            used.add(cache)
            split = ast.Call(func=ast.Attribute(value=ast.copy_location(
                                 ast.Name(id=string_name, ctx=ast.Load()), original),
                                 attr="split", ctx=ast.Load()),
                             args=[ast.Constant(value="")], keywords=[])
            assignment = ast.copy_location(ast.Assign(
                targets=[ast.copy_location(ast.Name(id=cache, ctx=ast.Store()), original)],
                value=split), stmt)
            count.args[0] = ast.copy_location(ast.Name(id=cache, ctx=ast.Load()), original)
            for access in accesses:
                access.value = ast.copy_location(ast.Name(id=cache, ctx=ast.Load()), access.value)
                access._runtime_annotation = "string"
            out.append(assignment)
            out.append(stmt)
        return out

    tree.body = transform(tree.body)


def _state_module_name(tree: ast.Module, module_name: Optional[str]) -> None:
    """`__name__` read as a value is the module's name: its dotted name inside a project,
    `"__main__"` for a file translated on its own (it is the program). The
    `if __name__ == "__main__":` guard was rewritten before this."""
    name = module_name or "__main__"

    class Name(ast.NodeTransformer):
        def visit_Name(self, node: ast.Name) -> ast.AST:
            if node.id == "__name__" and isinstance(node.ctx, ast.Load):
                return ast.copy_location(ast.Constant(value=name), node)
            return node

    if not any(isinstance(n, ast.Name) and n.id == "__name__" and isinstance(n.ctx, ast.Store)
               for n in ast.walk(tree)):
        Name().visit(tree)


def _lower_dataclass_fields(tree: ast.Module) -> None:
    """A class attribute declared with `dataclasses.field(...)` gets the default the call
    describes: `field(default=v)` is `v`, `field(default_factory=list)` (or `dict`, `set`) is
    the empty container the declared type already starts as, `field(default_factory=lambda: e)` is `e`, and any other factory
    `f` is `f()`. V gives every instance its own value of a field default, as the factory
    does. A `field(...)` with neither keeps no default. Only where `field` is imported
    from `dataclasses` and not bound again at module level."""
    names: Set[str] = set()
    positional: Set[str] = set()
    modules: Set[str] = set()
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom) and stmt.module == "dataclasses" and stmt.level == 0:
            names.update(a.asname or a.name for a in stmt.names if a.name == "field")
        elif isinstance(stmt, ast.ImportFrom) and stmt.module == "pydantic" and stmt.level == 0:
            # pydantic's `Field(default, ...)`: the default is kept, the validation
            # keywords (`ge`, `max_length`, `description`) have no V counterpart here
            positional.update(a.asname or a.name for a in stmt.names if a.name == "Field")
        elif isinstance(stmt, ast.Import):
            modules.update(a.asname or a.name for a in stmt.names if a.name == "dataclasses")
    for stmt in tree.body:
        bound = []
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound = [stmt.name]
        elif isinstance(stmt, ast.Assign):
            bound = [t.id for t in stmt.targets if isinstance(t, ast.Name)]
        names.difference_update(bound)
        positional.difference_update(bound)
        modules.difference_update(bound)
    if not names and not modules and not positional:
        return

    def is_field(call: ast.AST) -> bool:
        if not isinstance(call, ast.Call):
            return False
        if isinstance(call.func, ast.Name) and call.func.id in positional:
            return len(call.args) <= 1 and not any(isinstance(a, ast.Starred) for a in call.args)
        if call.args:
            return False
        if isinstance(call.func, ast.Name):
            return call.func.id in names
        return (isinstance(call.func, ast.Attribute) and call.func.attr == "field"
                and isinstance(call.func.value, ast.Name) and call.func.value.id in modules)

    for cls in ast.walk(tree):
        if not isinstance(cls, ast.ClassDef):
            continue
        for stmt in cls.body:
            if not (isinstance(stmt, ast.AnnAssign) and stmt.value is not None and is_field(stmt.value)):
                continue
            keywords = {k.arg: k.value for k in stmt.value.keywords if k.arg is not None}
            value: Optional[ast.expr] = None
            first = stmt.value.args[0] if stmt.value.args else None
            if first is not None and not (isinstance(first, ast.Constant) and first.value is Ellipsis):
                value = first  # `Field(0.5, ...)`; `Field(...)` marks a required field
            elif "default" in keywords:
                value = keywords["default"]
            elif "default_factory" in keywords:
                factory = keywords["default_factory"]
                if isinstance(factory, ast.Name) and factory.id in ("list", "dict", "set"):
                    # V's zero value of the declared type is the empty container
                    value = None
                elif isinstance(factory, ast.Lambda) and not (
                        factory.args.args or factory.args.vararg or factory.args.kwarg
                        or factory.args.kwonlyargs or factory.args.posonlyargs):
                    value = factory.body
                else:
                    value = ast.Call(func=factory, args=[], keywords=[])
            if value is not None:
                for part in ast.walk(value):
                    if not hasattr(part, "lineno"):
                        ast.copy_location(part, stmt.value)
            stmt.value = value
            stmt._field_call = True
            # `repr=False` leaves the field out of the text: not with `init` or `kw_only`,
            # which change the field a positional argument goes to
            stmt._text_hidden = (isinstance(keywords.get("repr"), ast.Constant)
                                 and keywords["repr"].value is False
                                 and not {"init", "kw_only"} & keywords.keys())


def _shows_float(node: Optional[ast.AST], floats: Iterable[int] = ()) -> bool:
    """Syntax whose value is a float whatever numbers its other names hold: a float literal,
    `float(...)`, a true division, a name bound by one of `floats`, or `+`, `-`, `*` with
    such an operand."""
    if isinstance(node, ast.UnaryOp):
        return isinstance(node.op, (ast.USub, ast.UAdd)) and _shows_float(node.operand, floats)
    if isinstance(node, ast.BinOp):
        return isinstance(node.op, ast.Div) or isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)) and (
            _shows_float(node.left, floats) or _shows_float(node.right, floats))
    if isinstance(node, ast.Call):
        return (isinstance(node.func, ast.Name) and node.func.id == "float"
                and getattr(node.func, "_binding", None) is None)
    if isinstance(node, ast.Name):
        return getattr(node, "_binding", None) in floats
    return isinstance(node, ast.Constant) and type(node.value) is float


def _float_names(tree: ast.Module, table: symbols.SymbolTable, bound: Dict[str, int],
                 parents: Dict[ast.AST, ast.AST]) -> Set[int]:
    """The bindings of a file translated alone that hold nothing but floats: a name bound once,
    by `name = value`, and a parameter of a module-level function that is only ever called, by
    its name and without `*` or `**`, where that value and each argument the parameter is
    given show a float (`_shows_float`)."""
    sources: Dict[int, List[Optional[ast.AST]]] = {}
    uses: Dict[str, List[ast.Name]] = {}
    for n in ast.walk(tree):
        target = (n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1
                  else n.target if isinstance(n, ast.AnnAssign) and n.value is not None else None)
        key = getattr(target, "_binding", None) if isinstance(target, ast.Name) else None
        if key is not None and len(table.bindings[key].sites) == 1:
            sources[key] = [n.value]
        if isinstance(n, ast.Name):
            uses.setdefault(n.id, []).append(n)
    for fn in tree.body:
        calls = [parents.get(n) for n in uses.get(getattr(fn, "name", ""), [])]
        if not (isinstance(fn, ast.FunctionDef) and not fn.decorator_list and bound.get(fn.name) == 1
                and not table.bindings[fn._binding].rebound
                and all(isinstance(c, ast.Call) and c.func is n and all(k.arg for k in c.keywords)
                        and not any(isinstance(a, ast.Starred) for a in c.args)
                        for n, c in zip(uses.get(fn.name, []), calls))):
            continue
        params = fn.args.posonlyargs + fn.args.args
        defaults = dict(zip([p.arg for p in params][::-1], fn.args.defaults[::-1]))
        for i, p in enumerate(params):
            if not table.bindings[p._binding].rebound:
                sources[p._binding] = [c.args[i] if i < len(c.args) else next(
                    (k.value for k in c.keywords if k.arg == p.arg), defaults.get(p.arg)) for c in calls]
    floats: Set[int] = set()
    while True:
        shown = {key for key, values in sources.items()
                 if key not in floats and all(_shows_float(v, floats) for v in values)}
        if not shown:
            return floats
        floats |= shown


def _lower_class_text(tree: ast.Module, table: Optional[symbols.SymbolTable],
                      standalone: bool) -> bool:
    """Python's `str()` of an instance is its `repr()` unless the class says otherwise, while V
    prints a struct dump. Decided from the file's own syntax, for a module-level class whose
    name is bound once, in a file with no star import, no name `str` and no text hook assigned
    through an attribute:

    - A class with `__repr__` and no `__str__` is marked `_repr_text`: the backend writes the
      V method `str()`, which `println`, interpolation and array text call, to return it.
      The class and its bases are undecorated or dataclasses, take no keyword, bind no
      `__str__` or `__format__` and inherit from nothing but each other, `object`,
      `NamedTuple`, `Generic` or `ABC`; `__repr__` is one plain method of `self` declared
      `-> str`, and no method of that name changes its object. So is an undecorated class
      with one such base and no `__repr__` of its own. The backend refuses the text where
      the f-strings or `%` formats of `__repr__` lose a conversion or format.
    - A dataclass (no `repr=` option) or NamedTuple with no other base and no subclass, whose
      body is methods that are not dunder hooks and fields annotated `int`, `float`, `str` or
      `bool`, none made by `field(...)` but one that says `repr=False`, records the names of
      the others in `_text_fields`: the backend writes `str()` giving `Name(field=repr, ...)`.
      Not where the file binds a name of a module that text imports (`pyrt`, `strconv`).
      Python keeps an int given to a `float` field and prints it as an int, while py2v holds
      an f64: a float field is listed in `_text_open_floats`, where the backend refuses the
      text of an integral value, unless every value the file stores in it is a float
      (`_shows_float`, `_float_names`).
    - `repr(x)` of a constructor call, or in a file translated alone of a name bound once by
      `x = C(...)`, calls `__repr__` for a class that is marked `_repr_text` or has its own
      `__str__` and no base, where that method is one f-string of `int` and `str` attributes
      (`worded`), and is `str(x)` for a class with `_text_fields`. Such a name is
      the only way to its instance: each use of it is in the scope that binds it and prints
      it or reaches an attribute, and no method of the file hands its object on. Not where
      a class defines `__new__`.
    - In a file translated alone, a function declared `-> tuple` whose every `return` makes
      one class with `_text_fields` returns that class, when each use of the function is a
      call that is printed, given to `str()` or an f-string field without a format, read for
      a field, or dropped, and each `return` gives each float field a float that nothing but
      a constructor call may change (`_shows_float`).

    Returns whether the tree changed."""
    if table is None or any(scope.has_star_import for scope in table.scopes):
        return False
    hooks = {"__str__", "__format__", "str"}
    bound: Dict[str, int] = {}
    for binding in table.bindings:
        bound[binding.name] = bound.get(binding.name, 0) + 1
    if "str" in bound or any(
            isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load)
            and n.attr in hooks | {"__repr__", "__class__"} for n in ast.walk(tree)):
        return False
    paths = _stable_import_paths(tree, table)
    classes = {stmt.name: stmt for stmt in tree.body if isinstance(stmt, ast.ClassDef)
               and bound.get(stmt.name) == 1 and not table.bindings[stmt._binding].rebound}
    own = {name: {b.name for b in table.bindings if table.scopes[b.scope]._node is cls}
           for name, cls in classes.items()}
    subclassed = {n.id for c in ast.walk(tree) if isinstance(c, ast.ClassDef)
                  for base in c.bases for n in ast.walk(base) if isinstance(n, ast.Name)}

    def plain(cls: ast.ClassDef) -> bool:
        return not cls.keywords and all(
            _qualified_import(d.func if isinstance(d, ast.Call) else d, paths)
            == "dataclasses.dataclass" for d in cls.decorator_list)

    def unhooked(cls: ast.ClassDef) -> bool:
        """str() of an instance reaches `object.__str__`, which calls its `__repr__`."""
        if not plain(cls) or own[cls.name] & hooks:
            return False
        for base in cls.bases:
            base = base.value if isinstance(base, ast.Subscript) else base
            parent = classes.get(base.id) if isinstance(base, ast.Name) else None
            if parent is not None and parent is not cls:
                if not unhooked(parent):
                    return False
            elif not (_qualified_import(base, paths) in ("typing.NamedTuple", "typing.Generic", "abc.ABC")
                      or isinstance(base, ast.Name) and base.id == "object" and "object" not in bound):
                return False
        return True

    def worded(cls: ast.ClassDef, method: ast.FunctionDef) -> bool:
        """`__repr__` returns one f-string of attributes declared `int` or `str` (a dataclass
        field, `self.x: int = ...`, or a parameter of `__init__` stored as it is, and stored
        nowhere else in the class) with no conversion and no format: the text py2v writes
        for these is Python's, which it is not for `!r`, a float given an int or `Any`."""
        def typed(annotation: Optional[ast.AST], value: Optional[ast.AST] = None) -> bool:
            return (isinstance(annotation, ast.Name) and annotation.id in ("int", "str")
                    and not (isinstance(value, ast.Constant) and value.value is None))

        known = {s.target.id for s in cls.body if cls.decorator_list and isinstance(s, ast.AnnAssign)
                 and isinstance(s.target, ast.Name) and typed(s.annotation, s.value)}
        stores: Dict[str, int] = {}
        for fn in [s for s in cls.body if isinstance(s, ast.FunctionDef)]:
            params = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs
                      if typed(a.annotation)} if fn.name == "__init__" and not any(
                isinstance(d, ast.Constant) and d.value is None
                for d in fn.args.defaults + fn.args.kw_defaults) else set()
            for s in ast.walk(fn):
                target = (s.target if isinstance(s, ast.AnnAssign) else s.targets[0]
                          if isinstance(s, ast.Assign) and len(s.targets) == 1 else None)
                if (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name)
                        and target.value.id == "self"):
                    stores[target.attr] = stores.get(target.attr, 0) + 1
                    if (typed(s.annotation, s.value) if isinstance(s, ast.AnnAssign)
                            else isinstance(s.value, ast.Name) and s.value.id in params):
                        known.add(target.attr)
        body = [s for s in method.body
                if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
        text = body[0].value if len(body) == 1 and isinstance(body[0], ast.Return) else None
        return isinstance(text, ast.JoinedStr) and all(
            isinstance(v, ast.Constant) or v.conversion == -1 and v.format_spec is None
            and isinstance(v.value, ast.Attribute) and isinstance(v.value.value, ast.Name)
            and v.value.value.id == "self" and v.value.attr in known
            and stores.get(v.value.attr, 0) <= 1 for v in text.values)

    reprs: Set[str] = set()
    mutating = _mutating_method_names(tree) if classes else set()
    for name, cls in classes.items():
        methods = [s for s in cls.body if getattr(s, "name", "") == "__repr__"]
        method = methods[0] if len(methods) == 1 else None
        args = getattr(method, "args", None)
        if (plain(cls) and isinstance(method, ast.FunctionDef) and not method.decorator_list
                and not table.bindings[method._binding].rebound and "__repr__" not in mutating
                and isinstance(method.returns, ast.Name) and method.returns.id == "str"
                and [a.arg for a in args.posonlyargs + args.args] == ["self"]
                and not (args.vararg or args.kwarg or args.kwonlyargs)):
            cls._repr_text = unhooked(cls)
            if (cls._repr_text or "__str__" in own[name] and not cls.bases) and worded(cls, method):
                reprs.add(name)

    # a child takes its base's mark, down any number of classes; a dataclass child writes
    # its own `__repr__`
    for _ in classes:
        for name, cls in classes.items():
            if (not getattr(cls, "_repr_text", False) and "__repr__" not in own[name]
                    and not cls.decorator_list and len(cls.bases) == 1
                    and isinstance(cls.bases[0], ast.Name) and cls.bases[0].id in classes
                    and unhooked(cls) and getattr(classes[cls.bases[0].id], "_repr_text", False)):
                cls._repr_text = True

    scalars = {"int", "float", "bool", "str"}
    for name, cls in classes.items():
        fields = [s for s in cls.body if isinstance(s, ast.AnnAssign)]
        names = [s.target.id for s in fields if isinstance(s.target, ast.Name)]
        decorator = cls.decorator_list[0] if len(cls.decorator_list) == 1 else None
        record = (not cls.bases and decorator is not None and not getattr(decorator, "args", [])
                  and all(k.arg not in (None, "repr") for k in getattr(decorator, "keywords", []))
                  if cls.decorator_list else len(cls.bases) == 1
                  and _qualified_import(cls.bases[0], paths) == "typing.NamedTuple")
        if (record and unhooked(cls) and name not in subclassed and names and name.isascii()
                and not any(n.startswith("__") for n in own[name])
                and not getattr(cls, "type_params", [])
                and not (scalars | {"pyrt", "strconv"}) & bound.keys() and len(names) == len(fields)
                and all(isinstance(s, (ast.AnnAssign, ast.FunctionDef, ast.Pass))
                        or isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                        for s in cls.body)
                and all(isinstance(s.annotation, ast.Name) and s.annotation.id in scalars
                        and s.target.id.isascii() and getattr(s, "_text_hidden", not hasattr(s, "_field_call"))
                        and not table.bindings[s.target._binding].rebound
                        and not any(isinstance(n, ast.Call) for n in ast.walk(s))
                        for s in fields)
                and all(n.attr in names for n in ast.walk(cls)
                        if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load))):
            cls._text_fields = (name, [s.target.id for s in fields if not getattr(s, "_text_hidden", False)])

    def given(call: ast.Call, fields: List[ast.AnnAssign]) -> Dict[Optional[str], Optional[ast.AST]]:
        """The value a constructor call gives each field, none where it unpacks `*` or `**`."""
        values: Dict[Optional[str], Optional[ast.AST]] = {s.target.id: s.value for s in fields}
        values.update(zip(list(values), call.args))
        values.update((k.arg, k.value) for k in call.keywords)
        unpacked = None in values or any(isinstance(a, ast.Starred) for a in call.args)
        return dict.fromkeys(values) if unpacked else values

    # A float field is open where one of these may give it something else: a constructor call
    # (its values, the defaults it leaves), a store through an attribute of that name, any other
    # use of the class (a classmethod's `cls`), or a hook that writes attributes or instances.
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    floats = _float_names(tree, table, bound, parents) if standalone else set()
    annotations = {m for n in ast.walk(tree) for a in (getattr(n, "annotation", None), getattr(n, "returns", None))
                   if isinstance(a, ast.AST) for m in ast.walk(a)}
    hooked = not standalone or any(
        isinstance(n, ast.Name) and n.id in ("setattr", "vars")
        or isinstance(n, ast.Attribute) and n.attr in ("__dict__", "__setattr__", "__class__", "_replace", "_make")
        or _qualified_import(n, paths) in ("dataclasses.replace", "copy.replace")
        or isinstance(n, ast.Call) and isinstance(n.func, ast.Call) and isinstance(n.func.func, ast.Name)
        and n.func.func.id == "type" for n in ast.walk(tree))
    for name, cls in classes.items():
        fields = [s for s in cls.body if isinstance(s, ast.AnnAssign)]
        shown = getattr(cls, "_text_fields", ("", []))[1]
        wanted = [s.target.id for s in fields if shown and s.annotation.id == "float" and s.target.id in shown]
        # opened by what is not a constructor call, and by the values constructor calls give
        stored = set(wanted) if hooked or any(
            isinstance(d, ast.Name) and d.id == "classmethod"
            for s in cls.body if isinstance(s, ast.FunctionDef) for d in s.decorator_list) else set()
        called: Set[str] = set()
        for n in ast.walk(tree) if wanted else ():
            user = parents.get(n)
            if isinstance(n, ast.Name) and n.id == name and n not in annotations:
                if isinstance(user, ast.Call) and user.func is n:
                    values = given(user, fields)
                    called.update(f for f in wanted if not _shows_float(values[f], floats))
                elif not (isinstance(user, ast.Call) and isinstance(user.func, ast.Name)
                          and user.func.id == "isinstance" and n in user.args[1:]):
                    stored.update(wanted)
            elif isinstance(n, ast.Attribute) and n.attr in wanted and not isinstance(n.ctx, ast.Load):
                if not (isinstance(user, (ast.Assign, ast.AnnAssign)) and _shows_float(user.value, floats)
                        or isinstance(user, ast.AugAssign)
                        and isinstance(user.op, (ast.Add, ast.Sub, ast.Mult, ast.Div))):
                    stored.add(n.attr)
        cls._text_open_floats = [f for f in wanted if f in stored | called]
        cls._text_stored_floats = stored

    def made(node: Optional[ast.AST]) -> str:
        """The class a constructor call names."""
        func = getattr(node, "func", None) if isinstance(node, ast.Call) else None
        return func.id if (isinstance(func, ast.Name) and func.id in classes
                           and "__new__" not in bound) else ""

    def keeps(fn: ast.AST) -> bool:
        """This method reaches its object's attributes and hands the object itself to nothing."""
        first = (fn.args.posonlyargs + fn.args.args)[:1]
        return bool(first or not fn.args.vararg) and all(
            isinstance(parents.get(n), ast.Attribute) for n in ast.walk(fn)
            if isinstance(n, ast.Name) and first and n.id == first[0].arg)

    # A name bound once to a new instance is the only way to that instance: no method hands
    # its object on, and each use of the name is in the scope that binds it, where it prints
    # the instance or reaches an attribute.
    alone = standalone and all(keeps(fn) for c in ast.walk(tree) if isinstance(c, ast.ClassDef)
                               for fn in c.body if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)))
    declared: Dict[int, str] = {}
    for n in ast.walk(tree):
        typ = made(getattr(n, "value", None)) if alone and isinstance(n, (ast.Assign, ast.AnnAssign)) else ""
        target = (n.target if isinstance(n, ast.AnnAssign) else n.targets[0]
                  if len(n.targets) == 1 else None) if typ else None
        key = getattr(target, "_binding", None)
        if (isinstance(target, ast.Name) and key is not None and not table.bindings[key].rebound
                and not isinstance(table.scopes[table.bindings[key].scope]._node, ast.ClassDef)):
            declared[key] = typ
    for n in ast.walk(tree):
        user = parents.get(n)
        key = getattr(n, "_binding", None)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and not (
                key in declared and getattr(n, "_scope", None) == table.bindings[key].scope and (
                    isinstance(user, (ast.Attribute, ast.FormattedValue))
                    or isinstance(user, ast.Call) and n in user.args and isinstance(user.func, ast.Name)
                    and user.func.id in ("repr", "str", "print") and user.func.id not in bound)):
            for other in [k for k in declared if k == key or key is None and table.bindings[k].name == n.id]:
                del declared[other]
    changed = False
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "repr"
                and "repr" not in bound and len(n.args) == 1 and not n.keywords):
            continue
        value = n.args[0]
        typ = made(value) or (declared.get(getattr(value, "_binding", None), "")
                              if isinstance(value, ast.Name) else "")
        if typ in reprs:
            n.func = ast.copy_location(ast.Attribute(value=value, attr="__repr__", ctx=ast.Load()), n)
            n.args = []
            changed = True
        elif typ and hasattr(classes[typ], "_text_fields"):
            n.func.id = "str"

    if standalone and "tuple" not in bound and "print" not in bound:
        parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}

        def consumed(use: ast.Name, fields: List[str]) -> bool:
            call = parents.get(use)
            user = parents.get(call)
            return isinstance(call, ast.Call) and call.func is use and (
                isinstance(user, ast.Expr)
                or isinstance(user, ast.Attribute) and isinstance(user.ctx, ast.Load) and user.attr in fields
                or isinstance(user, ast.FormattedValue) and user.format_spec is None
                and user.conversion in (-1, ord("s"), ord("r"))
                or isinstance(user, ast.Call) and call in user.args
                and isinstance(user.func, ast.Name) and user.func.id in ("print", "str"))

        for fn in tree.body:
            if not (isinstance(fn, ast.FunctionDef) and isinstance(fn.returns, ast.Name)
                    and fn.returns.id == "tuple" and not fn.decorator_list
                    and bound.get(fn.name) == 1 and not table.bindings[fn._binding].rebound):
                continue
            inner, stack = [], list(fn.body)
            while stack:
                node = stack.pop()
                inner.append(node)
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                    stack.extend(ast.iter_child_nodes(node))
            returns = [n.value for n in inner if isinstance(n, ast.Return)]
            kinds = {made(value) for value in returns}
            cls = classes.get(kinds.pop()) if len(kinds) == 1 else None
            uses = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == fn.name]
            if not (cls is not None and hasattr(cls, "_text_fields")
                    and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in inner)
                    and all(consumed(use, cls._text_fields[1]) for use in uses)):
                continue
            # each instance returned holds floats in its float fields, read as Python reads them
            fields = [s for s in cls.body if isinstance(s, ast.AnnAssign)]
            if all(_shows_float(given(value, fields)[s.target.id], floats)
                   and s.target.id not in cls._text_stored_floats
                   for value in returns for s in fields if s.annotation.id == "float"):
                fn.returns = ast.copy_location(ast.Name(id=cls.name, ctx=ast.Load()), fn.returns)
                changed = True
    return changed


def _drop_doctest_runs(tree: ast.Module) -> None:
    """`doctest.testmod()` runs the examples in docstrings, which a translation does not
    carry: the call is left out, also as `__import__("doctest").testmod()`."""
    names = {"testmod"} if any(
        isinstance(n, ast.ImportFrom) and n.module == "doctest"
        and any(a.name == "testmod" and a.asname is None for a in n.names)
        for n in ast.walk(tree)) else set()
    builtin_import = "import" not in _binding_keys(tree, set())  # no user `__import__`

    def is_run(stmt: ast.stmt) -> bool:
        if not (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call)):
            return False
        func = stmt.value.func
        if isinstance(func, ast.Name):
            return func.id in names
        receiver = getattr(func, "value", None)
        if (builtin_import and isinstance(receiver, ast.Call)
                and getattr(receiver.func, "id", "") == "__import__"
                and len(receiver.args) == 1 and isinstance(receiver.args[0], ast.Constant)):
            receiver = ast.Name(id=receiver.args[0].value)  # the module it imports
        return (isinstance(func, ast.Attribute) and func.attr == "testmod"
                and isinstance(receiver, ast.Name) and receiver.id == "doctest")

    for node in ast.walk(tree):
        for field_name in ("body", "orelse", "finalbody"):
            block = getattr(node, field_name, None)
            if isinstance(block, list) and any(isinstance(s, ast.stmt) and is_run(s) for s in block):
                kept = [s for s in block if not (isinstance(s, ast.stmt) and is_run(s))]
                block[:] = kept or [ast.copy_location(ast.Pass(), block[0])]


def _replace_nodes(tree: ast.AST, replacement: Any) -> None:
    """Put `replacement(node)` in the place of each node of `tree` it gives a node for."""
    for parent in list(ast.walk(tree)):
        for field_name, value in ast.iter_fields(parent):
            values = value if isinstance(value, list) else [value]
            new = [replacement(v) if isinstance(v, ast.AST) else None for v in values]
            if any(n is not None for n in new):
                new = [v if n is None else ast.copy_location(n, v) for n, v in zip(new, values)]
                setattr(parent, field_name, new if isinstance(value, list) else new[0])


def _is_float_text(node: ast.AST) -> bool:
    """An f-string of one field formatted with a lowercase `e`, `f` or `g` type and at most a
    sign and a precision: text Python's float() reads and V's lenient `.f64()` reads alike."""
    field = node.values[0] if isinstance(node, ast.JoinedStr) and len(node.values) == 1 else None
    spec = getattr(field, "format_spec", None)
    return (isinstance(field, ast.FormattedValue) and field.conversion == -1
            and isinstance(spec, ast.JoinedStr) and len(spec.values) == 1
            and isinstance(spec.values[0], ast.Constant)
            and re.fullmatch(r"[+-]?(\.[0-9]+)?[efg]", str(spec.values[0].value)) is not None)


def _lower_sys_reads(tree: ast.Module) -> None:
    """`sys.maxsize`, and `maxsize` imported from `sys`, are the literal 2**63 - 1 of a 64-bit
    CPython, so they take the path of a wide integer literal; `sys.set_int_max_str_digits(0)`
    is left out, as it lifts a limit no V conversion has; `sys.argv[i]` gets `_argv_item`.
    Only where the name read is bound by an unconditional import at module level or in the
    `__main__` block, before it, and nowhere else; and the literal only as a comparison operand,
    alone or in a constant expression (unary minus, `+` or `-` a literal): py2v's arithmetic on
    a stored or passed wide value wraps."""
    imported: Dict[str, Tuple[str, Tuple[int, int]]] = {}
    guard = [s for f in tree.body if getattr(f, "_main_guard", False) for s in f.body]
    for node in tree.body + guard:
        if isinstance(node, ast.Import):
            wanted = [a for a in node.names if a.name == "sys"]
        elif isinstance(node, ast.ImportFrom) and node.module == "sys" and not node.level:
            wanted = [a for a in node.names if a.name == "maxsize"]
        else:
            continue
        for a in wanted:
            if (a.asname or a.name).lower().strip("_") not in _binding_keys(tree, {id(a)}):
                imported[a.asname or a.name] = (a.name, (node.lineno, node.col_offset))
    parents = {id(child): parent for parent in ast.walk(tree)
               for child in ast.iter_child_nodes(parent)}

    def reads(name: ast.AST, what: str) -> bool:
        found = imported.get(name.id) if isinstance(name, ast.Name) else None
        return found is not None and found[0] == what and found[1] < (name.lineno, name.col_offset)

    def compared(node: ast.AST) -> bool:
        parent = parents.get(id(node))
        while isinstance(parent, ast.UnaryOp) or (
                isinstance(parent, ast.BinOp) and isinstance(parent.op, (ast.Add, ast.Sub))
                and isinstance(parent.right if parent.left is node else parent.left, ast.Constant)):
            node, parent = parent, parents.get(id(parent))
        return isinstance(parent, ast.Compare)

    def replacement(node: ast.AST) -> Optional[ast.AST]:
        call = getattr(node, "value", None)
        if (isinstance(node, ast.Expr) and isinstance(call, ast.Call) and not call.keywords
                and getattr(call.func, "attr", "") == "set_int_max_str_digits"
                and reads(getattr(call.func, "value", None), "sys") and len(call.args) == 1
                and isinstance(call.args[0], ast.Constant) and call.args[0].value == 0
                and type(call.args[0].value) is int):
            return ast.Pass()
        if isinstance(node, ast.Subscript) and reads(getattr(node.value, "value", None), "sys"):
            node._argv_item = node.value.attr == "argv" and not isinstance(node.slice, ast.Slice)
        name, module = ((node.value, "sys") if isinstance(node, ast.Attribute)
                        and node.attr == "maxsize" else (node, "maxsize"))
        if (reads(name, module) and isinstance(getattr(node, "ctx", None), ast.Load)
                and compared(node)):
            return ast.Constant(value=9223372036854775807, kind=None)
        return None

    _replace_nodes(tree, replacement)


def _name_declared_classes(tree: ast.Module, project: Optional[ProjectFacts]) -> None:
    """`type(x).__name__`, and `type(x)` as a whole f-string field, become CPython's text
    where `_mark_isinstance_subjects` set `_type_class`. Only in a single-file translation
    of a module that binds no `type`, defines no class and imports nothing that makes a
    subclass of int or str (an IntEnum member is translated as a plain int)."""
    plain = ("__future__", "doctest", "math", "sys", "typing")
    if project is not None or "type" in _binding_keys(tree, set()) or any(
            isinstance(n, ast.ClassDef)
            or isinstance(n, ast.Import) and any(a.name not in plain for a in n.names)
            or isinstance(n, ast.ImportFrom) and (n.level or n.module not in plain)
            for n in ast.walk(tree)):
        return

    def replacement(node: ast.AST) -> Optional[ast.expr]:
        cls = getattr(getattr(node, "value", None), "_type_class", "")
        if (cls and isinstance(node, ast.Attribute) and node.attr == "__name__"
                and isinstance(node.ctx, ast.Load)):
            return ast.Constant(value=cls, kind=None)
        if cls and isinstance(node, ast.FormattedValue) and node.format_spec is None:
            return ast.Constant(value=f"<class '{cls}'>", kind=None)
        return None

    _replace_nodes(tree, replacement)


def _runtime_call(name: str, args: List[ast.expr], like: ast.AST) -> ast.expr:
    """`pyrt.<name>(args)`, the runtime's form of an operation on a value of unknown type."""
    if (name == "box" and len(args) == 1 and isinstance(args[0], ast.Constant)
            and args[0].value is None):
        # None has no V type to box: it is the runtime's own None
        none = ast.Attribute(value=ast.Name(id="pyrt", ctx=ast.Load()), attr="none_",
                             ctx=ast.Load())
        for part in ast.walk(none):
            ast.copy_location(part, like)
        none._dynamic = True
        return none
    if name == "box" and len(args) == 1 and (
            isinstance(args[0], ast.List) and not args[0].elts
            or isinstance(args[0], ast.Dict) and not args[0].keys):
        # An empty display has no element type for V to box: the runtime makes it.
        name = "empty_list" if isinstance(args[0], ast.List) else "empty_dict"
        args = []
    if name == "box" and len(args) == 1 and isinstance(args[0], ast.Tuple) and not args[0].elts:
        name = "tuple_of"
        args = []
    call = ast.Call(func=ast.Attribute(value=ast.Name(id="pyrt", ctx=ast.Load()), attr=name,
                                       ctx=ast.Load()), args=args, keywords=[])
    for part in ast.walk(call):
        if not hasattr(part, "lineno"):
            ast.copy_location(part, like)
    result_types = {"length": "int", "truth": "bool", "truth_option": "bool", "instance_truth": "bool", "truth_length": "bool", "eq": "bool", "has": "bool", "is_none": "bool",
                    "str": "string", "object_identity": "int", "same_object": "bool",
                    "to_int": "int", "to_exact_int": "int", "to_float": "float", "to_exact_float": "float",
                    "to_str": "string", "type_name": "string", "to_bool": "bool", "elements": "list[Any]",
                    "unpack": "list[Any]"}
    call._runtime_annotation = result_types.get(name, "")
    call._dynamic = not call._runtime_annotation
    return call


def _annotate_parameters_from_calls(tree: ast.Module, table: Optional[symbols.SymbolTable],
                                    facts: Optional[infer.TypeFacts]) -> None:
    """In a file translated on its own every call of its functions is in the file, so a
    parameter without an annotation takes the type its calls give it, when that is one
    plain type (`def biggest(xs)` called with `[3, 9, 4]` becomes `xs: list[int]`). A
    function that is also used as a value is left alone: such a call is not visible."""
    if table is None or facts is None:
        return
    used_as_value = set()
    called = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            called.add(id(node.func))
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and id(node) not in called:
            used_as_value.add(getattr(node, "_binding", None))
    known = {b["id"]: b.get("inferred") for b in facts.bindings}
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if fn.decorator_list or getattr(fn, "_binding", None) in used_as_value:
            continue
        positional = fn.args.posonlyargs + fn.args.args
        for position, arg in enumerate(positional + fn.args.kwonlyargs):
            if arg.annotation is not None or (position == 0 and arg.arg in ("self", "cls")):
                continue
            type_id = known.get(getattr(arg, "_binding", None))
            if type_id is None:
                continue
            text = _annotation_for_type(facts.types, type_id)
            if text:
                arg.annotation = _annotation_node(text, arg)


def _annotate_returns(tree: ast.Module, facts: Optional[infer.TypeFacts]) -> None:
    """A function without a return annotation takes the return type its body shows, when
    that is one plain type."""
    if facts is None:
        return
    returns = {f["scope"]: f.get("ret_inferred") for f in facts.functions}
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.returns is not None:
            continue
        if fn.decorator_list or _is_generator(fn):
            continue
        type_id = returns.get(getattr(fn, "_scope_id", None))
        if type_id is None:
            continue
        text = _annotation_for_type(facts.types, type_id)
        if text:
            fn.returns = _annotation_node(text, fn)


def _lower_local_tuple_returns(tree: ast.Module, table: Optional[symbols.SymbolTable],
                               facts: Optional[infer.TypeFacts]) -> None:
    """Use V multiple returns for fixed heterogeneous tuples only unpacked here."""
    if table is None or facts is None:
        return
    functions = [fn for fn in tree.body if isinstance(fn, ast.FunctionDef)
                 and isinstance(fn.returns, ast.Subscript)
                 and isinstance(fn.returns.slice, ast.Tuple) and not fn.decorator_list
                 and fn.body and isinstance(fn.body[-1], ast.Return) and not _is_generator(fn)]
    if not functions:
        return
    returns = {f["binding"]: f.get("ret_inferred") for f in facts.functions}
    parents = {id(child): parent for parent in ast.walk(tree)
               for child in ast.iter_child_nodes(parent)}
    reads: dict[int, list[ast.Name]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            binding = getattr(node, "_binding", None)
            if binding in returns:
                reads.setdefault(binding, []).append(node)
    paths = _stable_import_paths(tree, table)
    for fn in functions:
        binding = getattr(fn, "_binding", None)
        inferred = returns.get(binding)
        annotation = fn.returns
        if inferred is None or binding is None or table.bindings[binding].rebound:
            continue
        if not isinstance(annotation, ast.Subscript) or not isinstance(annotation.slice, ast.Tuple):
            continue
        base = annotation.value
        if not (_qualified_import(base, paths) == "typing.Tuple"
                or isinstance(base, ast.Name) and base.id == "tuple"
                and getattr(base, "_binding", None) is None):
            continue
        typ = facts.types[inferred]
        if typ["k"] != "tuple" or len(typ["elems"]) != len(annotation.slice.elts):
            continue
        scalar = {"int": "int", "str": "string", "bool": "bool", "float": "f64"}
        kinds = [facts.types[element]["k"] for element in typ["elems"]]
        if len(set(kinds)) < 2 or any(kind not in scalar for kind in kinds):
            continue
        if not all(isinstance(ann, ast.Name) and ann.id == kind
                   and getattr(ann, "_binding", None) is None
                   for ann, kind in zip(annotation.slice.elts, kinds)):
            continue
        if any(not isinstance(node.value, ast.Tuple) for node in ast.walk(fn)
               if isinstance(node, ast.Return)):
            continue
        calls: list[ast.Call] = []
        for read in reads.get(binding, []):
            call = parents[id(read)]
            consumer = parents.get(id(call))
            if not (isinstance(call, ast.Call) and call.func is read
                    and isinstance(consumer, ast.Assign) and consumer.value is call
                    and len(consumer.targets) == 1 and isinstance(consumer.targets[0], ast.Tuple)
                    and len(consumer.targets[0].elts) == len(kinds)
                    and all(isinstance(target, ast.Name) and target.id != "_"
                            and (bid := getattr(target, "_binding", None)) is not None
                            and len(table.bindings[bid].sites) == 1
                            for target in consumer.targets[0].elts)):
                break
            calls.append(call)
        else:
            name = "(" + ", ".join(scalar[kind] for kind in kinds) + ")"
            fn.returns = ast.copy_location(ast.Name(id=name, ctx=ast.Load()), annotation)
            for call in calls:
                call._runtime_annotation = name


def _mark_declared_callees(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Tie an unpacked call to the one definition in this file that it names."""
    if table is None:
        return
    def stable(node: ast.AST) -> Optional[int]:
        binding = getattr(node, "_binding", None)
        if binding is None or table.bindings[binding].rebound:
            return None
        return binding if len(table.bindings[binding].sites) == 1 else None

    nodes = list(ast.walk(tree))
    functions = {stable(fn): fn for fn in nodes if isinstance(fn, ast.FunctionDef)
                 and not fn.decorator_list and not _is_generator(fn)}
    functions.pop(None, None)
    classes = [node for node in nodes if isinstance(node, ast.ClassDef)]
    # An unrebound x = Class(...) gives an exact local receiver class without
    # guessing from runtime values or the spelling of the method name.
    declared_classes = {stable(cls): cls for cls in classes}
    declared_classes.pop(None, None)
    instances: dict[int, int] = {}
    for assign in nodes:
        if (isinstance(assign, ast.Assign) and len(assign.targets) == 1
                and isinstance(assign.targets[0], ast.Name)
                and isinstance(assign.value, ast.Call)
                and isinstance(assign.value.func, ast.Name)):
            instance_id = stable(assign.targets[0])
            class_id = stable(assign.value.func)
            if instance_id is not None and class_id in declared_classes:
                instances[instance_id] = class_id
    names = [item.name for cls in classes for item in cls.body
             if isinstance(item, ast.FunctionDef)]
    methods: dict[tuple[int, str], ast.FunctionDef] = {}
    named_methods: dict[tuple[int, str], ast.FunctionDef] = {}
    for cls in classes:
        own = {item.name: item for item in cls.body if isinstance(item, ast.FunctionDef)
               and names.count(item.name) == 1 and not item.decorator_list
               and not _is_generator(item)}
        cls_id = stable(cls)
        if cls_id is not None:
            named_methods.update({(cls_id, name): fn for name, fn in own.items()})
        for item in cls.body:
            if isinstance(item, ast.FunctionDef) and item.args.args and not item.decorator_list:
                receiver = stable(item.args.args[0])
                if receiver is not None:
                    methods.update({(receiver, name): fn for name, fn in own.items()})
    for node in nodes:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Tuple) and isinstance(node.value, ast.Call)):
            continue
        elts = node.targets[0].elts
        bound = {elt.id for elt in elts if isinstance(elt, ast.Name)}
        # V's multiple assignment must not move a base that an earlier target rebinds.
        if not all(isinstance(elt, (ast.Name, ast.Subscript)) or
                   isinstance(elt, ast.Attribute) and isinstance(elt.value, ast.Name)
                   and elt.value.id not in bound for elt in elts):
            continue
        func = node.value.func
        if isinstance(func, ast.Name):
            node.value._callee = functions.get(stable(func))
        elif isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            receiver_id = stable(func.value)
            node.value._callee = methods.get((getattr(func.value, "_binding", None), func.attr))
            if node.value._callee is None and receiver_id in instances:
                node.value._callee = named_methods.get((instances[receiver_id], func.attr))


def _lower_exit_statements(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """A resolved exit statement raises SystemExit with its original argument."""
    if table is None:
        return
    builtin_imports = {
        getattr(alias, "_binding", None)
        for stmt in ast.walk(tree)
        if isinstance(stmt, ast.ImportFrom) and stmt.module == "builtins" and stmt.level == 0
        for alias in stmt.names if alias.name == "SystemExit"
    }
    for stmt in ast.walk(tree):
        if not isinstance(stmt, ast.Raise) or stmt.exc is None:
            continue
        name = stmt.exc.func if isinstance(stmt.exc, ast.Call) else stmt.exc
        if (isinstance(name, ast.Name) and name.id == "SystemExit"
                and getattr(name, "_binding", None) is not None
                and getattr(name, "_binding") not in builtin_imports):
            # The runtime currently treats the *spelling* SystemExit as the
            # built-in exception. Do not silently exit for a user-defined name.
            raise SyntaxError(f"py2v cannot lower shadowed SystemExit at line {stmt.lineno}")
    if any(binding.name == "SystemExit" for binding in table.bindings):
        return
    imported: Dict[int, str] = {}
    import_lines: Dict[int, int] = {}
    for stmt in tree.body:
        if isinstance(stmt, ast.Import):
            for alias in stmt.names:
                binding = getattr(alias, "_binding", None)
                if binding is not None and alias.name == "sys" and not table.bindings[binding].rebound:
                    imported[binding] = "sys"
                    import_lines[binding] = stmt.lineno
        elif isinstance(stmt, ast.ImportFrom) and stmt.module == "sys" and stmt.level == 0:
            for alias in stmt.names:
                binding = getattr(alias, "_binding", None)
                if binding is not None and alias.name == "exit" and not table.bindings[binding].rebound:
                    imported[binding] = "sys.exit"
                    import_lines[binding] = stmt.lineno

    changed = any(isinstance(node, ast.Attribute) and node.attr == "exit"
                  and isinstance(node.ctx, (ast.Store, ast.Del))
                  and isinstance(node.value, ast.Name)
                  and imported.get(getattr(node.value, "_binding", None)) == "sys"
                  for node in ast.walk(tree))

    def exit_call(node: ast.Call) -> bool:
        if isinstance(node.func, ast.Name):
            binding = getattr(node.func, "_binding", None)
            return (binding is None and node.func.id in ("exit", "quit")
                    or not changed and imported.get(binding) == "sys.exit"
                    and import_lines[binding] < node.lineno)
        if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            binding = getattr(node.func.value, "_binding", None)
            return (not changed and node.func.attr == "exit" and imported.get(binding) == "sys"
                    and import_lines[binding] < node.lineno)
        return False

    class Lower(ast.NodeTransformer):
        def visit_Try(self, node: ast.Try) -> ast.AST:
            # A bare finally can be run before the exit. Catching SystemExit
            # still requires guarded exception lowering.
            return node if node.finalbody and node.handlers else self.generic_visit(node)

        def visit_With(self, node: ast.With) -> ast.AST:
            return node

        def visit_AsyncWith(self, node: ast.AsyncWith) -> ast.AST:
            return node

        def visit_Expr(self, node: ast.Expr) -> ast.AST:
            call = node.value
            if (isinstance(call, ast.Call) and exit_call(call) and len(call.args) <= 1
                    and not call.keywords and not any(isinstance(arg, ast.Starred) for arg in call.args)):
                args = [_runtime_call("box", [arg], arg)
                        if isinstance(arg, ast.Constant) and arg.value is None else arg for arg in call.args]
                exc = ast.copy_location(ast.Call(
                    func=ast.copy_location(ast.Name(id="SystemExit", ctx=ast.Load()), node),
                    args=args, keywords=[]), node)
                return ast.copy_location(ast.Raise(exc=exc, cause=None), node)
            return self.generic_visit(node)

    Lower().visit(tree)


def _drop_unreachable_type_errors(tree: ast.Module) -> None:
    """A type guard the emitter has proved true cannot raise in the output."""
    for node in ast.walk(tree):
        if (not isinstance(node, ast.If) or node.orelse or len(node.body) != 1
                or not isinstance(node.body[0], ast.Raise) or not isinstance(node.test, ast.UnaryOp)
                or not isinstance(node.test.op, ast.Not)):
            continue
        call = node.test.operand
        if (not isinstance(call, ast.Call) or call.keywords or len(call.args) != 2
                or not isinstance(call.func, ast.Name) or call.func.id != "isinstance"
                or getattr(call.func, "_binding", None) is not None):
            continue
        subject, cls = call.args
        if (isinstance(subject, ast.Name) and isinstance(cls, ast.Name)
                and getattr(cls, "_binding", None) is None and cls.id in ("int", "float", "str", "bool")
                and cls.id == getattr(call, "_subject_class", "")):
            node.body = [ast.copy_location(ast.Pass(), node.body[0])]


def _erase_typing_casts(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Erase typing's identity call only when its type argument has no runtime effect."""
    if table is None:
        return
    imported: Dict[int, str] = {}
    import_lines: Dict[int, int] = {}
    for stmt in tree.body:
        if isinstance(stmt, ast.Import):
            for alias in stmt.names:
                if alias.name in ("typing", "typing_extensions"):
                    binding = getattr(alias, "_binding", None)
                    if binding is not None and not table.bindings[binding].rebound:
                        imported[binding] = alias.name
                        import_lines[binding] = stmt.lineno
        elif (isinstance(stmt, ast.ImportFrom) and stmt.level == 0
              and stmt.module in ("typing", "typing_extensions")):
            for alias in stmt.names:
                binding = getattr(alias, "_binding", None)
                if binding is not None and not table.bindings[binding].rebound:
                    imported[binding] = stmt.module + "." + alias.name
                    import_lines[binding] = stmt.lineno

    builtin_types = {"int", "float", "str", "bool", "bytes", "list", "dict", "set",
                     "frozenset", "tuple", "object", "type", "complex"}
    arities = {"list": 1, "set": 1, "frozenset": 1, "dict": 2, "type": 1,
               "List": 1, "Set": 1, "FrozenSet": 1, "Dict": 2, "Mapping": 2,
               "MutableMapping": 2, "Sequence": 1, "Iterable": 1, "Iterator": 1,
               "Awaitable": 1, "Optional": 1, "Type": 1}
    atoms = set(arities) | {"Any", "AnyStr", "NoReturn", "Never", "Callable", "Tuple", "Union"}

    def qualified(node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return imported.get(getattr(node, "_binding", None), "")
        if isinstance(node, ast.Attribute):
            base = qualified(node.value)
            return base + "." + node.attr if base else ""
        return ""

    written = {qualified(node) for node in ast.walk(tree) if isinstance(node, ast.Attribute)
               and isinstance(node.ctx, (ast.Store, ast.Del))}

    def type_name(node: ast.AST) -> str:
        if (isinstance(node, ast.Name) and getattr(node, "_binding", None) is None
                and node.id in builtin_types):
            return node.id
        name = qualified(node)
        if name in written:
            return ""
        tail = name.rsplit(".", 1)[-1]
        return tail if name.startswith(("typing.", "typing_extensions.")) and tail in atoms else ""

    def native_union(node: ast.AST) -> bool:
        if isinstance(node, ast.Name):
            return type_name(node) in builtin_types
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            if isinstance(node.left, ast.Constant) and node.left.value is None:
                return native_union(node.right)
            if isinstance(node.right, ast.Constant) and node.right.value is None:
                return native_union(node.left)
            return native_union(node.left) and native_union(node.right)
        return False

    def checked_type(node: ast.AST) -> bool:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return False
        if isinstance(node, (ast.Name, ast.Attribute)) and type_name(node) in ("Optional", "Union"):
            return False
        return pure_type(node)

    def pure_type(node: ast.AST) -> bool:
        if isinstance(node, ast.Constant):
            return node.value is None or isinstance(node.value, str)
        if isinstance(node, (ast.Name, ast.Attribute)):
            return bool(type_name(node))
        if isinstance(node, ast.BinOp):
            return sys.version_info >= (3, 10) and native_union(node)
        if not isinstance(node, ast.Subscript):
            return False
        name = type_name(node.value)
        parts = list(node.slice.elts) if isinstance(node.slice, ast.Tuple) else [node.slice]
        # Builtin aliases store parameters without typing's ForwardRef validation.
        parameter = pure_type if name in builtin_types else checked_type
        if name == "Callable" and len(parts) == 2:
            first = parts[0]
            arguments = (isinstance(first, ast.Constant) and first.value is Ellipsis
                         or isinstance(first, ast.List) and all(checked_type(item) for item in first.elts))
            return arguments and checked_type(parts[1])
        if (name in ("tuple", "Tuple") and len(parts) == 2
                and isinstance(parts[1], ast.Constant) and parts[1].value is Ellipsis):
            return parameter(parts[0])
        return (name in arities and len(parts) == arities[name]
                or name in ("tuple", "Tuple", "Union") and bool(parts)) and all(
                    parameter(item) for item in parts)

    class Lower(ast.NodeTransformer):
        def visit_Call(self, node: ast.Call) -> ast.AST:
            self.generic_visit(node)
            name = qualified(node.func)
            if (name in ("typing.cast", "typing_extensions.cast") and len(node.args) == 2
                    and name not in written and not node.keywords
                    and not isinstance(node.args[1], ast.Starred)
                    and (isinstance(node.args[0], ast.Constant) or pure_type(node.args[0]))
                    and all(import_lines.get(getattr(part, "_binding", None), -1) < node.lineno
                            for expression in (node.func, node.args[0]) for part in ast.walk(expression)
                            if isinstance(part, ast.Name))):
                return node.args[1]
            return node

    Lower().visit(tree)


def _lower_frozensets(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Construct the builtin immutable set through the runtime's iterable adapter."""
    if table is None or any(binding.name == "pyrt" for binding in table.bindings):
        return
    class Annotations(ast.NodeTransformer):
        def visit_Name(self, node: ast.Name) -> ast.AST:
            if node.id == "frozenset" and getattr(node, "_binding", None) is None:
                return ast.copy_location(ast.Name(id="Any", ctx=ast.Load()), node)
            return node

        def visit_Subscript(self, node: ast.Subscript) -> ast.AST:
            if (isinstance(node.value, ast.Name) and node.value.id == "frozenset"
                    and getattr(node.value, "_binding", None) is None):
                element = node.slice
                if (isinstance(element, ast.Name) and element.id in (
                        "str", "int", "float", "bool", "bytes", "object")
                        and getattr(element, "_binding", None) is None):
                    return ast.copy_location(ast.Name(id="Any", ctx=ast.Load()), node)
                return node
            return self.generic_visit(node)

    for node in ast.walk(tree):
        if isinstance(node, ast.arg) and node.annotation is not None:
            node.annotation = Annotations().visit(node.annotation)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.returns is not None:
            node.returns = Annotations().visit(node.returns)
        elif isinstance(node, ast.AnnAssign):
            node.annotation = Annotations().visit(node.annotation)
    if not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
               and node.func.id == "frozenset" and getattr(node.func, "_binding", None) is None
               for node in ast.walk(tree)):
        return
    frozen_bindings: Set[int] = set()
    proven_reads: Set[int] = set()
    origins: Dict[int, ast.expr] = {}
    module_statements = {id(stmt) for stmt in tree.body}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            proven_reads.update(_definitely_assigned_loads(fn))
    for stmt in ast.walk(tree):
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            target, value = stmt.targets[0], stmt.value
        elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
            target, value = stmt.target, stmt.value
        else:
            continue
        binding = getattr(target, "_binding", None) if isinstance(target, ast.Name) else None
        if binding is not None and not table.bindings[binding].rebound:
            if table.bindings[binding].scope != 0 or id(stmt) in module_statements:
                origins[binding] = value

    def literal_origin(node: ast.Name) -> Optional[ast.expr]:
        current: ast.expr = node
        seen: Set[int] = set()
        while isinstance(current, ast.Name):
            binding = getattr(current, "_binding", None)
            if binding is None or binding in seen or binding not in origins:
                return None
            seen.add(binding)
            value = origins[binding]
            if id(current) not in proven_reads and not (
                    table.bindings[binding].scope == 0
                    and (value.lineno, value.col_offset) < (current.lineno, current.col_offset)):
                return None
            current = value
        if isinstance(current, ast.Constant) and isinstance(current.value, float):
            return current
        if (isinstance(current, ast.UnaryOp) and isinstance(current.op, (ast.USub, ast.UAdd))
                and isinstance(current.operand, ast.Constant) and isinstance(current.operand.value, float)):
            return current
        return None

    def hashable_literal(node: ast.AST) -> bool:
        if isinstance(node, ast.Constant):
            return node.value is None or isinstance(node.value, (bool, int, float, str, bytes))
        if isinstance(node, ast.Tuple):
            return all(hashable_literal(item) for item in node.elts)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            return isinstance(node.operand, ast.Constant) and type(node.operand.value) in (int, float)
        return bool(getattr(node, "_frozen_literal", False))

    def literal_iterable(node: ast.AST) -> bool:
        if isinstance(node, ast.Constant):
            return isinstance(node.value, (str, bytes))
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            return all(hashable_literal(item) for item in node.elts)
        return False

    def boxed(node: ast.expr) -> ast.expr:
        # Recover readonly float literals only through proven assignments.
        if isinstance(node, ast.Name):
            literal = literal_origin(node)
            if literal is not None:
                return boxed(copy.deepcopy(literal))
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            number = _runtime_call("to_float", [_runtime_call("box", [node], node)], node)
            return _runtime_call("box", [number], node)
        if (isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd))
                and isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, float)):
            number = _runtime_call("to_float", [_runtime_call("box", [node.operand], node)], node)
            signed = ast.copy_location(ast.UnaryOp(op=node.op, operand=number), node)
            return _runtime_call("box", [signed], node)
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)) and not any(
                isinstance(item, ast.Starred) for item in node.elts):
            items = ast.copy_location(ast.List(elts=[boxed(item) for item in node.elts],
                                               ctx=ast.Load()), node)
            packed = items if items.elts else _runtime_call(
                "elements", [_runtime_call("empty_list", [], node)], node)
            if isinstance(node, ast.Tuple):
                return _runtime_call("Value", [_runtime_call("new_tuple", [packed], node)], node)
            if isinstance(node, ast.Set):
                made = _runtime_call("new_set", [packed], node)
                made._api = "__pyrt__.new_set"
                return _runtime_call("Value", [made], node)
            return _runtime_call("box", [items], node)
        return _deep_box(node)

    class Lower(ast.NodeTransformer):
        def visit_Call(self, node: ast.Call) -> ast.AST:
            self.generic_visit(node)
            if not (isinstance(node.func, ast.Name) and node.func.id == "frozenset"
                    and getattr(node.func, "_binding", None) is None
                    and len(node.args) <= 1 and not node.keywords
                    and not any(isinstance(arg, ast.Starred) for arg in node.args)):
                return node
            iterable = node.args[0] if node.args else ast.copy_location(
                ast.List(elts=[], ctx=ast.Load()), node)
            literal = literal_iterable(iterable)
            result = _runtime_call("frozenset_from", [boxed(iterable)], node)
            result._api = "__pyrt__.frozenset_from"
            result._frozen_literal = literal
            return result

    Lower().visit(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) and getattr(
                node.value, "_api", "") == "__pyrt__.frozenset_from":
            frozen_bindings.update(getattr(target, "_binding", -1) for target in node.targets
                                   if isinstance(target, ast.Name))

    class Membership(ast.NodeTransformer):
        def visit_Compare(self, node: ast.Compare) -> ast.AST:
            self.generic_visit(node)
            if len(node.ops) != 1 or not isinstance(node.ops[0], (ast.In, ast.NotIn)):
                return node
            right = node.comparators[0]
            if not (isinstance(right, ast.Name) and getattr(right, "_binding", None) in frozen_bindings
                    or isinstance(right, ast.Call) and getattr(right, "_api", "") == "__pyrt__.frozenset_from"):
                return node
            call = _runtime_call("item_in", [boxed(node.left), right], node)
            call._api = "__pyrt__.item_in"
            if isinstance(node.ops[0], ast.NotIn):
                return ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=call), node)
            return call

    Membership().visit(tree)


def _lower_dynamic_values(tree: ast.Module, table: Optional[symbols.SymbolTable],
                          facts: Optional[infer.TypeFacts],
                          any_lists: Optional[set] = None) -> None:
    """Operations on a value whose type the code does not show go through the runtime.

    A parameter with no annotation, and whatever is computed from one, is emitted as the
    runtime's value (`Any`). V has no indexing, iteration, truth or equality for it, so
    `xs[0]` becomes `pyrt.item_at(xs, 0)`, `for x in xs` visits `pyrt.elements(xs)`, a
    truth test is `pyrt.truth(x)`, `a == b` is `pyrt.eq(a, b)`, `len(x)` is
    `pyrt.length(x)`, and an operand of known type beside a dynamic one is boxed.

    `any_lists` are the names declared as a list of runtime values: their items and the
    variable of a loop over one are dynamic, and a list or tuple appended to one is boxed
    (V's `<<` would add its elements instead)."""
    if table is None or facts is None:
        return
    if any(b.name == "pyrt" for b in table.bindings):
        return
    any_lists = any_lists or set()
    external_imports = getattr(tree, "_external_imports", {})
    analyzer = tree._infer_raw
    named_enums = {cls._binding: cls._named_enum_members for cls in tree.body
                   if getattr(cls, "_named_enum_members", None) and getattr(cls, "_binding", None) is not None}

    def enum_type(node: ast.expr) -> Tuple[str, List[str]]:
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        if type_id is None:
            return "", []
        kind = facts.types[type_id]["k"]
        if kind not in ("class", "instance"):
            return "", []
        entry = facts.types[type_id]
        binding = entry.get("class_binding")
        if binding is not None:
            return kind, named_enums.get(binding, [])
        module, _, name = entry.get("name", "").rpartition(".")
        external = analyzer.externals.get(module, {}).get("classes", {}).get(name, {})
        return kind, external.get("named_enum_members", [])

    has_star_import = any(scope.has_star_import for scope in table.scopes)

    def mark_integer_key_max(node: ast.Call) -> None:
        # Keep the native list and use a non-capturing integer member selector.
        if (has_star_import or not isinstance(node.func, ast.Name) or node.func.id != "max"
                or getattr(node.func, "_binding", None) is not None or len(node.args) != 1
                or len(node.keywords) != 1 or node.keywords[0].arg != "key"):
            return
        items = node.args[0]
        key = node.keywords[0].value
        items_kind = _truth_kind(items, facts)
        if (not isinstance(items, ast.Name) or dynamic(items) or getattr(items, "_ref_vtype", "")
                or items_kind not in ("list", "set") or not isinstance(key, ast.Lambda)):
            return
        args = key.args
        member = key.body
        if (len(args.args) != 1 or args.posonlyargs or args.kwonlyargs or args.defaults
                or args.vararg or args.kwarg or not isinstance(member, ast.Attribute)
                or not isinstance(member.value, ast.Name)
                or getattr(member.value, "_binding", None) != getattr(args.args[0], "_binding", None)):
            return
        # Native enum values are distinct, so a set cannot introduce a tie that depends on order.
        if (getattr(member, "_api", "") == "__py2v__.enum_value"
                or (items_kind == "list" and _truth_kind(member, facts) == "int"
                    and context.scalar_annotation(member) != "u64")):
            node._api = "__py2v__.max_integer_key"

    def optional_text(typ: Dict[str, Any]) -> bool:
        return typ["k"] == "union" and {member["k"] for member in typ["members"]} == {"str", "none"}

    def parameter_converter(typ: Optional[Dict[str, Any]]) -> str:
        if typ is None:
            return ""
        if typ["k"] == "tuple_of" and typ["elem"]["k"] == "str":
            return "string_sequence"
        if (typ["k"] == "instance" and typ["name"] == "collections.abc.Sequence"
                and [arg["k"] for arg in typ["args"]] == ["str"]):
            return "string_sequence"
        if optional_text(typ):
            return "optional_string"
        if typ["k"] == "str":
            return "require_text"
        if typ["k"] == "int":
            return "require_int"
        return ""

    optional_text_bindings = {
        b["id"] for b in facts.bindings if b["declared"] is not None
        and optional_text(infer.structural_type(facts.types, b["declared"]))
    }

    # A native string can stand in for a text sequence only if the callee
    # observes its elements through str.join. Other use may observe its type
    # or identity, even when the parameter is annotated as a sequence.
    join_inputs = {
        id(node.args[0]) for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and node.func.attr == "join" and len(node.args) == 1 and not node.keywords
        and _truth_kind(node.func.value, facts) == "str"
    }
    seen_loads = {
        getattr(node, "_binding", None) for node in ast.walk(tree)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and id(node) in join_inputs
    }
    iteration_only = seen_loads - {
        getattr(node, "_binding", None) for node in ast.walk(tree)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and id(node) not in join_inputs
    }

    def narrowed_optional_text(arg: ast.expr) -> bool:
        return (isinstance(arg, ast.Name) and getattr(arg, "_binding", None) in optional_text_bindings
                and context.scalar_annotation(arg) == "string")

    typed_parameters: Dict[int, List[Tuple[str, str]]] = {}
    for function in facts.functions:
        binding = function["binding"]
        if (binding is None or table.bindings[binding].rebound
                or table.scopes[table.bindings[binding].scope].kind != "module"):
            continue
        params = []
        for p in function["params"]:
            own = p["binding"]
            if own is None:
                continue
            declared = infer.structural_type(facts.types, p["declared"]) if p["declared"] is not None else None
            target = parameter_converter(declared)
            if target == "string_sequence" and own in iteration_only and not table.bindings[own].rebound:
                target = "joined_string_sequence"
            params.append((table.bindings[own].name, target))
        if any(convert for _, convert in params):
            typed_parameters[binding] = params

    def call_parameters(func: ast.expr) -> List[Tuple[str, str]]:
        if not isinstance(func, ast.Name):
            return []
        binding = getattr(func, "_binding", None)
        if binding in typed_parameters:
            return typed_parameters[binding]
        if binding not in analyzer.imports or not analyzer.externals:
            return []
        path = analyzer.qname(func)
        if not path:
            return []
        entry = analyzer.external_entry(path)
        if entry is None or entry["kind"] != "function":
            return []
        return [(p["name"], parameter_converter(p["declared"])) for p in entry["data"]["params"]]

    def checked_argument(arg: ast.expr, converter: str, own: bool = False) -> ast.expr:
        if own and converter in ("require_text", "require_int") and dynamic(arg):
            # A runtime value at a parameter this file declares `int` or `str`: Python's
            # value when it is one, the runtime's TypeError when it is not.
            converted = _runtime_call("to_str" if converter == "require_text" else "to_exact_int",
                                      [arg], arg)
            converted._dynamic = False
            return converted
        if converter in ("string_sequence", "joined_string_sequence", "optional_string") and dynamic(arg):
            parameter = converter.replace("_", " ")
            return unsupported_argument(arg, f"boxed value for {parameter} may have a different Python type")
        if converter in ("string_sequence", "joined_string_sequence") and _truth_kind(arg, facts) == "str":
            if converter == "joined_string_sequence":
                return native_call("text_characters", [arg], arg, "[]string")
            return unsupported_argument(arg, "callee may observe str passed to its sequence parameter")
        if converter == "require_text":
            if narrowed_optional_text(arg):
                return native_call("required_text", [arg], arg, "string")
        return arg

    def unsupported_argument(arg: ast.expr, reason: str) -> ast.Call:
        detail = ast.copy_location(ast.Constant(value=f"line {arg.lineno}: {reason}"), arg)
        return native_call("unsupported_annotated_call", [arg, detail], arg, "")

    def native_call(name: str, args: List[ast.expr], origin: ast.expr, annotation: str) -> ast.Call:
        func = ast.copy_location(ast.Name(id=name, ctx=ast.Load()), origin)
        call = ast.copy_location(ast.Call(func=func, args=args, keywords=[]), origin)
        call._api = "__py2v__." + name
        call._runtime_annotation = annotation
        return call

    inferred_bindings = {b["id"]: b.get("inferred") for b in facts.bindings}

    # An empty set needs its runtime identity, equality and hashability checks.
    empty_sets = set()
    set_bindings = set()
    may_handle_index_error = any(isinstance(node, ast.Try) and node.handlers for node in ast.walk(tree))

    assignments = []
    for node in ast.walk(tree):
        target = (node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1
                  else node.target if isinstance(node, ast.AnnAssign) else None)
        if not isinstance(target, ast.Name) or node.value is None:
            continue
        binding_id = getattr(target, "_binding", None)
        if binding_id is not None:
            assignments.append((node, target, binding_id))
    # Dicts written out with text keys only, bound once: V declares them `map[string]T`.
    text_key_dicts = {
        binding_id for node, _, binding_id in assignments
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict) and node.value.keys
        and not table.bindings[binding_id].rebound
        and all(isinstance(k, ast.Constant) and isinstance(k.value, str) for k in node.value.keys)}
    for node, target, binding_id in sorted(assignments, key=lambda item: (
            item[1].lineno, item[1].col_offset)):
        binding = table.bindings[binding_id]
        scope = table.scopes[binding.scope]
        if scope.kind == "class":
            continue
        call = node.value
        empty = (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                 and call.func.id == "set" and getattr(call.func, "_binding", None) is None
                 and not call.args and not call.keywords)
        first = min(binding.sites)[:2] == (target.lineno, target.col_offset)
        if empty and (first or binding_id in set_bindings):
            empty_sets.add(id(call))
            set_bindings.add(binding_id)
            if isinstance(node, ast.AnnAssign):
                node.annotation = _annotation_node("Any", node.annotation)

    def optional_dynamic_annotation(annotation: Optional[ast.expr]) -> bool:
        text = _unparse_expr(annotation).replace("typing.", "").replace(" ", "") if annotation else ""
        return text in ("Optional[Any]", "Any|None", "None|Any",
                        "Optional[object]", "object|None", "None|object")

    optional_functions = {fn._binding for fn in ast.walk(tree)
                          if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
                          and getattr(fn, "_binding", None) is not None
                          and not table.bindings[fn._binding].rebound
                          and optional_dynamic_annotation(fn.returns)}
    optional_bindings = set()
    optional_aliases: dict[int, set[int]] = {}
    for stmt in ast.walk(tree):
        if isinstance(stmt, ast.arg) and optional_dynamic_annotation(stmt.annotation):
            optional_bindings.add(getattr(stmt, "_binding", None))
        target = (stmt.targets[0] if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                  else stmt.target if isinstance(stmt, ast.AnnAssign) else None)
        binding = getattr(target, "_binding", None) if isinstance(target, ast.Name) else None
        if binding is None:
            continue
        if isinstance(stmt, ast.AnnAssign) and optional_dynamic_annotation(stmt.annotation):
            optional_bindings.add(binding)
        if isinstance(stmt.value, ast.Call) and isinstance(stmt.value.func, ast.Name):
            if getattr(stmt.value.func, "_binding", None) in optional_functions:
                optional_bindings.add(binding)
        elif isinstance(stmt.value, ast.Name):
            source = getattr(stmt.value, "_binding", None)
            if source is not None:
                optional_aliases.setdefault(source, set()).add(binding)
    optional_bindings.discard(None)
    pending = list(optional_bindings)
    while pending:
        for alias in optional_aliases.get(pending.pop(), ()):
            if alias not in optional_bindings:
                optional_bindings.add(alias)
                pending.append(alias)

    def optional_value(node: ast.AST) -> bool:
        return (isinstance(node, ast.Name) and getattr(node, "_binding", None) in optional_bindings
                or isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and getattr(node.func, "_binding", None) in optional_functions)

    def any_list_annotation(annotation: Optional[ast.AST], binding_id: Optional[int] = None) -> bool:
        if annotation is None:
            return False
        text = _unparse_expr(annotation).replace("typing.", "")
        if text in ("list", "List") and binding_id is not None:
            # The later bare-container pass gives these parameters their inferred element type.
            type_id = inferred_bindings.get(binding_id)
            if type_id is not None and _annotation_for_type(facts.types, type_id):
                return False
        return text in (
            "list", "List", "list[Any]", "List[Any]", "list[object]", "List[object]")

    # Functions and bindings declared as lists with no known element type.
    any_list_functions = set()
    int_list_result_scopes = {
        f["scope"] for f in facts.functions
        if (inferred := f.get("ret_inferred")) is not None
        and (result := facts.types[inferred])["k"] == "list"
        and facts.types[result["elem"]]["k"] == "int"
    }
    native_int_list_functions: set[int] = set()
    any_list_parameters: Dict[int, List[bool]] = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            binding_id = getattr(fn, "_binding", None)
            if any_list_annotation(fn.returns):
                any_list_functions.add(binding_id)
                if (binding_id is not None and not table.bindings[binding_id].rebound
                        and not fn.decorator_list and isinstance(fn.returns, ast.Name)
                        and fn.returns.id in ("list", "List")
                        and getattr(fn, "_scope_id", None) in int_list_result_scopes):
                    native_int_list_functions.add(binding_id)
            flags = [any_list_annotation(a.annotation, getattr(a, "_binding", None))
                     for a in fn.args.args]
            if binding_id is not None and any(flags) and not table.bindings[binding_id].rebound:
                any_list_parameters[binding_id] = flags
            for arg in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs:
                if any_list_annotation(arg.annotation, getattr(arg, "_binding", None)):
                    any_lists.add(getattr(arg, "_binding", None))
        elif isinstance(fn, ast.AnnAssign) and isinstance(fn.target, ast.Name):
            if any_list_annotation(fn.annotation):
                any_lists.add(getattr(fn.target, "_binding", None))
    any_lists.discard(None)
    any_list_functions.discard(None)

    def any_list(node: ast.AST) -> bool:
        if isinstance(node, ast.ListComp):
            return dynamic(node.elt)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            return getattr(node.func, "_binding", None) in any_list_functions
        if isinstance(node, ast.Call) and getattr(node, "_api", ""):
            # a runtime call declared as giving a list of runtime values
            return _runtime_api().get(node._api, {}).get("returns") == "list[Any]"
        return getattr(node, "_any_list", False) or (
            isinstance(node, ast.Name) and getattr(node, "_binding", None) in any_lists)
    # The bindings the backend declares as `Any`: parameters with no annotation (the
    # receiver and the parameters of `__init__`, which the backend types from the fields,
    # are not among them), then every local that is only ever given a dynamic value.
    dynamic_bindings = set(set_bindings) | external_imports.keys()
    dynamic_returning = set()
    native_operators = {id(fn) for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)
                        for fn in cls.body if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and _dunder_to_v_op(fn.name) in (
                            "+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">=")}
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.name == "__init__":
            continue
        positional = fn.args.posonlyargs + fn.args.args
        for position, arg in enumerate(positional + fn.args.kwonlyargs):
            # V types an unannotated operator operand as its receiver's class.
            untyped = ((arg.annotation is None and id(fn) not in native_operators)
                       or arg.annotation is not None and _unparse_expr(arg.annotation) in (
                           "Any", "object", "typing.Any"))
            if untyped and not (position == 0 and arg.arg in ("self", "cls")):
                binding_id = getattr(arg, "_binding", None)
                if binding_id is not None:
                    dynamic_bindings.add(binding_id)

    # A local declared `name: Any`, and its first value where that is None or a display.
    for node in ast.walk(tree):
        if (isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
                and _unparse_expr(node.annotation) in ("Any", "object", "typing.Any")):
            binding_id = getattr(node.target, "_binding", None)
            if binding_id is None or table.scopes[table.bindings[binding_id].scope].kind != "function":
                continue
            dynamic_bindings.add(binding_id)
            if node.value is not None and (_is_display(node.value) or (
                    isinstance(node.value, ast.Constant) and node.value.value is None)):
                node.value = _deep_box(node.value)

    # Functions of this file with no return annotation that return a value: the backend
    # declares their result as `Any`. Their parameters, by position, for call sites.
    dynamic_functions: Dict[int, List[bool]] = {}
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef) or fn.name == "__init__" or fn.decorator_list:
            continue
        binding_id = getattr(fn, "_binding", None)
        if binding_id is None or table.bindings[binding_id].rebound:
            continue
        if table.scopes[table.bindings[binding_id].scope].kind != "module":
            continue
        if fn.args.vararg or fn.args.kwarg or fn.args.kwonlyargs or fn.args.posonlyargs:
            continue
        # Where the older return inference names a type, the backend declares that type.
        returns_value = ((fn.returns is None and not _is_void_function(fn)
                          and not _is_generator(fn) and _infer_return_type(fn) == "")
                         or fn.returns is not None and _unparse_expr(fn.returns) in (
                             "Any", "object", "typing.Any"))
        flags = [getattr(a, "_binding", None) in dynamic_bindings for a in fn.args.args]
        if returns_value or any(flags):
            dynamic_functions[binding_id] = flags
            if returns_value:
                dynamic_returning.add(binding_id)

    # A dict declared with values of no stated type (`dict`, `dict[str, Any]`): what a
    # subscript of it gives is a runtime value. Functions of this file returning one,
    # parameters declared as one, and names only ever given one.
    any_dict_texts = ("dict", "Dict", "dict[str, Any]", "Dict[str, Any]", "dict[str, object]",
                      "dict[int, Any]", "Dict[int, Any]", "dict[int, object]")

    def any_dict_annotation(annotation: Optional[ast.AST]) -> bool:
        return annotation is not None and _unparse_expr(annotation).replace("typing.", "") in any_dict_texts

    any_dict_functions = set()
    any_dict_bindings = set()
    # which positional parameters of a function of this file are declared as such a dict
    any_dict_parameters: Dict[int, List[bool]] = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any_dict_annotation(fn.returns):
                any_dict_functions.add(getattr(fn, "_binding", None))
            flags = [any_dict_annotation(a.annotation) for a in fn.args.args]
            binding_id = getattr(fn, "_binding", None)
            if any(flags) and binding_id is not None and not table.bindings[binding_id].rebound:
                any_dict_parameters[binding_id] = flags
            for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs:
                binding_id = getattr(a, "_binding", None)
                if (any_dict_annotation(a.annotation) and binding_id is not None
                        and not table.bindings[binding_id].rebound):
                    any_dict_bindings.add(binding_id)
    for node in ast.walk(tree):
        if (isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
                and any_dict_annotation(node.annotation)):
            binding_id = getattr(node.target, "_binding", None)
            # A fully known inferred map retains its native representation.
            context = AnalysisContext(table=table, facts=facts)
            native = context.native_map_annotation(node)
            if binding_id is not None and native is None:
                any_dict_bindings.add(binding_id)
                if isinstance(node.value, ast.Dict):
                    node.value.values = [_deep_box(v) for v in node.value.values]
    any_dict_functions.discard(None)

    def any_dict(node: ast.AST) -> bool:
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            return getattr(node.func, "_binding", None) in any_dict_functions
        return isinstance(node, ast.Name) and getattr(node, "_binding", None) in any_dict_bindings

    def any_dict_get(node: ast.AST) -> bool:
        """A string-keyed dictionary's get returns a runtime value, including None."""
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and any_dict(node.func.value)
                and not node.keywords and len(node.args) in (1, 2)
                and not any(isinstance(a, ast.Starred) for a in node.args)):
            return False
        key_type = getattr(node.args[0], "_assumed", getattr(node.args[0], "_type", None))
        if key_type is None or facts.types[key_type]["k"] != "str":
            return False
        return len(node.args) == 1 or dynamic(node.args[1]) or boxable(node.args[1])

    # `a or b` and `a and b` used as conditions keep V's operators; used for their value,
    # with a value of unknown type first, the runtime chooses.
    tested_values = set()

    def mark_tested(node: ast.expr) -> None:
        tested_values.add(id(node))
        if isinstance(node, ast.BoolOp):
            for value in node.values:
                mark_tested(value)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            mark_tested(node.operand)

    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.IfExp, ast.Assert)):
            mark_tested(node.test)
        elif isinstance(node, ast.comprehension):
            for condition in node.ifs:
                mark_tested(condition)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            mark_tested(node.operand)

    def runs_free(node: ast.AST) -> bool:
        # evaluating it early changes nothing: a constant, a name, a display of those
        if isinstance(node, (ast.Constant, ast.Name)):
            return True
        if isinstance(node, (ast.List, ast.Tuple)):
            return all(runs_free(e) for e in node.elts)
        if isinstance(node, ast.Dict):
            return all(k is not None and runs_free(k) for k in node.keys) and all(
                runs_free(v) for v in node.values)
        return isinstance(node, ast.Attribute) and runs_free(node.value)

    def chosen_value(node: ast.AST) -> bool:
        return (isinstance(node, ast.BoolOp) and id(node) not in tested_values
                and (all(isinstance(v, (ast.Name, ast.Constant)) for v in node.values[:-1])
                     or all(runs_free(v) for v in node.values[1:]))
                and dynamic(node.values[0])
                and all(dynamic(v) or boxable(v) for v in node.values))

    def dynamic_method_call(node: ast.AST) -> bool:
        """A method called on a value of unknown type: the runtime finds
        the method from what the value is when the call runs."""
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and not node.keywords
                and not getattr(node, "_api", "")
                and not any(isinstance(a, ast.Starred) for a in node.args)
                and dynamic(node.func.value))

    def choice_boxable(node: ast.AST) -> bool:
        # Native mutable references must keep their aliases. A fresh display
        # can be boxed when its contents are runtime values or immutable leaves.
        if dynamic(node):
            return True
        if _is_display(node):
            values = node.values if isinstance(node, ast.Dict) else node.elts
            return all(choice_boxable(value) for value in values)
        return _truth_kind(node, facts) in ("int", "float", "str", "bool", "none", "bytes")

    # The fields the backend declares `Any`, by each name that holds an instance of their class.
    held_fields: Dict[int, Set[str]] = {}

    def held_field(node: ast.AST) -> bool:
        return (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                and node.attr in held_fields.get(getattr(node.value, "_binding", None), ()))

    def dynamic(node: ast.AST) -> bool:
        if id(node) in empty_sets:
            return True
        if getattr(node, "_dynamic", False):
            return True
        if isinstance(node, ast.Name):
            return getattr(node, "_binding", None) in dynamic_bindings
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            binding_id = getattr(node.func, "_binding", None)
            return binding_id in dynamic_returning or binding_id in dynamic_bindings
        if (isinstance(node, ast.Call) and not isinstance(node.func, ast.Attribute)
                and not node.keywords and not any(isinstance(a, ast.Starred) for a in node.args)
                and dynamic(node.func)):
            return True
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
            return not getattr(node, "_api", "") and (dynamic(node.value) or held_field(node))
        if isinstance(node, ast.IfExp):
            branches = (node.body, node.orelse)
            return any(dynamic(b) for b in branches) and all(choice_boxable(b) for b in branches)
        if any_dict_get(node) or dynamic_method_call(node) or chosen_value(node):
            return True
        if isinstance(node, ast.Subscript) and not isinstance(node.slice, ast.Slice):
            return dynamic(node.value) or any_list(node.value) or any_dict(node.value)
        if isinstance(node, ast.Subscript) and node.slice.step is None:
            return dynamic(node.value)
        if isinstance(node, ast.BinOp) and isinstance(
                node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)):
            return dynamic(node.left) or dynamic(node.right)
        return False

    for node in ast.walk(tree):
        if (isinstance(node, (ast.For, ast.comprehension)) and any_list(node.iter)
                and isinstance(node.target, ast.Name)):
            binding_id = getattr(node.target, "_binding", None)
            if binding_id is not None and len(table.bindings[binding_id].sites) == 1:
                dynamic_bindings.add(binding_id)
        if not (isinstance(node, (ast.For, ast.comprehension))
                and isinstance(node.target, (ast.Tuple, ast.List)) and len(node.target.elts) == 2
                and isinstance(node.iter, ast.Call) and isinstance(node.iter.func, ast.Attribute)
                and node.iter.func.attr == "items" and not node.iter.args and not node.iter.keywords
                and any_dict(node.iter.func.value)):
            continue
        value = node.target.elts[1]
        binding_id = getattr(value, "_binding", None)
        if isinstance(value, ast.Name) and binding_id is not None and len(table.bindings[binding_id].sites) == 1:
            dynamic_bindings.add(binding_id)

    # A local is dynamic when each of its bindings is a plain assignment of a dynamic value.
    assigned: Dict[int, List[ast.expr]] = {}
    other_sites = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            binding_id = getattr(node.targets[0], "_binding", None)
            if binding_id is not None:
                assigned.setdefault(binding_id, []).append(node.value)
    # `x += v` binds x as `x = x + v` does: with its plain assignments, all of x's values.
    augmented: Dict[int, List[ast.AugAssign]] = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and isinstance(
                node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod))):
            augmented.setdefault(getattr(node.target, "_binding", None), []).append(node)
    for binding in table.bindings:
        plain = len(assigned.get(binding.id, []))
        if binding.is_param or len(binding.sites) != plain:
            other_sites.add(binding.id)
    mixed = {b: assigned[b] + [n.value for n in nodes] for b, nodes in augmented.items()
             if b in assigned and not table.bindings[b].is_param
             and not any(_is_display(v) for v in assigned[b] + [n.value for n in nodes])
             and len(table.bindings[b].sites) == len(assigned[b]) + len(nodes)}
    # The variable of a loop over a value of unknown type is one too.
    loop_targets = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.comprehension)) and isinstance(node.target, ast.Name):
            binding_id = getattr(node.target, "_binding", None)
            if binding_id is not None and len(table.bindings[binding_id].sites) == 1:
                loop_targets.append((binding_id, node.iter))

    # Flat unpacking binds runtime values. Rebindings and nested/starred targets
    # need their own type/assignment analysis and keep their existing paths.
    unpackings = []
    for node in ast.walk(tree):
        target = (node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1
                  else node.target if isinstance(node, ast.For) else None)
        if not isinstance(target, (ast.Tuple, ast.List)) or not target.elts:
            continue
        bindings = [getattr(e, "_binding", None) for e in target.elts]
        if (all(isinstance(e, ast.Name) for e in target.elts)
                and all(e.id == "_" or b is not None and len(table.bindings[b].sites) == 1
                        for e, b in zip(target.elts, bindings))):
            unpackings.append((node, [b for e, b in zip(target.elts, bindings) if e.id != "_"]))
    def boxable(node: ast.AST) -> bool:
        # a value of a known plain type, None, or a display: the runtime value of it is made
        if _is_display(node) or isinstance(node, ast.Constant) and node.value is None:
            return True
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        return type_id is not None and facts.types[type_id]["k"] in ("int", "float", "str", "bool")

    def holdable(node: ast.AST) -> bool:
        # a new list, None, a plain value or a runtime value: boxing it loses no alias
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult) and isinstance(node.left, ast.List):
            return holdable(node.left) and boxable(node.right) and not _is_display(node.right)
        if isinstance(node, ast.List):
            return _is_display(node) and all(holdable(e) for e in node.elts)
        return dynamic(node) or boxable(node) and not _is_display(node)

    # A field with no declared or proven type is the backend's `Any`: `_class_field_types`
    # decides, and the backend reads the same declarations. It is a runtime value when
    # everything the file assigns to an attribute of its name or to an item of one, on any
    # object, is one the runtime can hold; a field given an object of this file, or an
    # existing list, keeps its emission, and so does a list whose identity the backend
    # keeps in a `pyrt.ListRef`.
    stores: Dict[str, List[Optional[ast.expr]]] = {}
    assigned_fields: Set[int] = set()
    for stmt in ast.walk(tree):
        target = (stmt.targets[0] if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                  else getattr(stmt, "target", None))
        while isinstance(target, ast.Subscript):
            target = target.value
        if isinstance(target, ast.Attribute):
            assigned_fields.add(id(target))
            stores.setdefault(target.attr, []).append(getattr(stmt, "value", None))
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and (getattr(node, "_ref_vtype", "") or not (
                isinstance(node.ctx, ast.Load) or id(node) in assigned_fields)):
            stores.setdefault(node.attr, []).append(None)
    slots = _collect_slots_by_class(tree)
    _class_field_types(tree, slots)
    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    inherited = {base.id for cls in classes for base in cls.bases if isinstance(base, ast.Name)}
    for cls in classes:
        declared = _extract_class_declarations(cls, slots)
        declared.update(cls._initializer_field_types)
        # what a class hierarchy shares keeps its emission, and so does a class with a method
        # refused for the identity of a list
        alone = not cls.bases and cls.name not in inherited and not any(
            getattr(n, "_list_identity_error", "") for n in ast.walk(cls))
        receivers = {getattr(fn.args.args[0], "_binding", None) for fn in cls.body
                     if isinstance(fn, ast.FunctionDef) and fn.args.args and not any(
                         getattr(d, "id", "") in ("staticmethod", "classmethod")
                         for d in fn.decorator_list)}
        cls._held_fields = {name for name, typ in declared.items()
                            if alone and not typ and name in stores}
        held_fields.update((receiver, cls._held_fields) for receiver in receivers)
        # so is a name declared as the class, and a name bound once, to a call of it
        for b in facts.bindings:
            declared_as = facts.types[b["declared"]] if b["declared"] is not None else {}
            if (declared_as.get("k") == "instance"
                    and declared_as.get("class_binding", -1) == getattr(cls, "_binding", None)):
                held_fields[b["id"]] = cls._held_fields
        for binding_id, values in assigned.items():
            made = values[0].func if isinstance(values[0], ast.Call) else None
            if (binding_id not in other_sites and len(values) == 1 and isinstance(made, ast.Name)
                    and getattr(made, "_binding", None) == getattr(cls, "_binding", -1)
                    and not table.bindings[made._binding].rebound):
                held_fields[binding_id] = cls._held_fields
        while True:
            lost = {name for name in cls._held_fields
                    if not all(v is not None and holdable(v) for v in stores[name])}
            if not lost:
                break
            cls._held_fields -= lost

    while True:
        # every value dynamic, or at least one and the others of a plain type (boxed where
        # they are assigned)
        grown = {b for b, values in assigned.items()
                 if b not in dynamic_bindings and b not in other_sites
                 and any(dynamic(v) for v in values)
                 and all(dynamic(v) or boxable(v) for v in values)}
        grown |= {b for b, values in mixed.items()
                  if b not in dynamic_bindings and any(dynamic(v) for v in values)
                  and all(dynamic(v) or boxable(v) for v in values)}
        grown |= {b for b, iterable in loop_targets
                  if b not in dynamic_bindings and (dynamic(iterable) or any_list(iterable))}
        for node, bindings in unpackings:
            source = node.iter if isinstance(node, ast.For) else node.value
            if dynamic(source) or isinstance(node, ast.For) and any_list(source):
                grown |= set(bindings) - dynamic_bindings
        lists = {b for b, values in assigned.items()
                 if b not in other_sites and all(any_list(v) for v in values)} - any_lists
        dicts = {b for b, values in assigned.items()
                 if b not in other_sites and all(any_dict(v) for v in values)} - any_dict_bindings
        if not (grown or lists or dicts):
            break
        dynamic_bindings |= grown
        any_lists |= lists
        any_dict_bindings |= dicts

    # A name given only list comprehensions that collect values of unknown type is a list
    # of runtime values.
    any_lists |= {b for b, values in assigned.items()
                  if b not in other_sites and values
                  and all(isinstance(v, ast.ListComp) and dynamic(v.elt) for v in values)}

    runtime_lists = {b for b, values in assigned.items()
                     if b not in other_sites and any(isinstance(v, ast.ListComp) for v in values)
                     and all(isinstance(v, ast.List) or
                             isinstance(v, ast.ListComp) and dynamic(v.elt) for v in values)}
    any_lists |= _declare_block_locals(tree, table, facts, dynamic_bindings, runtime_lists)

    # Names the code declares `int`, `float`, `str` or `bool`: V declares them so, whatever
    # inference makes of the values they are given.
    declared_plain = {b["id"] for b in facts.bindings if b["declared"] is not None
                      and infer.structural_type(facts.types, b["declared"])["k"] in (
                          "int", "float", "str", "bool")}

    def known(node: ast.AST) -> bool:
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        return (type_id is not None and facts.types[type_id]["k"] in (
            "int", "float", "str", "bool", "list", "dict", "none")) or runtime_instance(node) or (
            isinstance(node, ast.Name) and getattr(node, "_binding", None) in declared_plain)

    def runtime_instance(node: ast.AST) -> bool:
        named = getattr(node, "_api_returns", "")
        if isinstance(node, ast.Name):
            named = getattr(tree, "_runtime_binding_types", {}).get(
                getattr(node, "_binding", None), named)
        if _runtime_api().get(named, {}).get("dynamic_attributes", False):
            return True
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        if type_id is None:
            return False
        typ = facts.types[type_id]
        return typ["k"] == "instance" and _runtime_api().get(
            typ.get("name", ""), {}).get("dynamic_attributes", False)

    def boxed(node: ast.expr) -> ast.expr:
        return _runtime_call("box", [node], node) if known(node) else node

    def container(node: ast.AST) -> bool:
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        return (type_id is not None and facts.types[type_id]["k"] == "list") or runtime_instance(node)

    def sequence(node: ast.AST) -> bool:
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        return isinstance(node, (ast.List, ast.Tuple, ast.ListComp)) or (
            type_id is not None and facts.types[type_id]["k"] in ("list", "tuple", "tuple_of"))

    def runtime_result(node: ast.AST) -> bool:
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "pyrt")

    # A runtime value put where the code declares `int` or `str` is converted there: Python's
    # value when it is one, the runtime's TypeError when it is not (a bool is not taken as
    # an int, since it prints as True or False). Lists declared `list[int]` or `list[str]`.
    sinks = {"int": "to_exact_int", "str": "to_str", "float": "to_exact_float", "bool": "to_bool"}
    list_sinks: Dict[int, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.arg, ast.AnnAssign)) and node.annotation is not None:
            owner = node if isinstance(node, ast.arg) else node.target
            text = _unparse_expr(node.annotation).replace("List[", "list[")
            for element, converter in sinks.items():
                if text == f"list[{element}]" and getattr(owner, "_binding", None) is not None:
                    list_sinks[owner._binding] = converter

    def converted(value: ast.expr, converter: str) -> ast.expr:
        result = _runtime_call(converter, [value], value)
        result._dynamic = False
        return result

    # Locals V declares from a runtime call are `pyrt.Value`, which has none of the
    # operators of the file's `Any`.
    value_locals: Set[int] = set()
    declared_locals: Set[int] = set()

    def valued(node: ast.AST) -> bool:
        return runtime_result(node) or (isinstance(node, ast.Name)
                                        and getattr(node, "_binding", None) in value_locals)

    def fresh_boxable(node: ast.expr) -> bool:
        # Boxing a native mutable container copies it. Only new displays, immutable leaves,
        # and existing runtime handles can cross this boundary without losing an alias.
        if dynamic(node) or runtime_instance(node):
            return True
        if _is_display(node):
            values = node.values if isinstance(node, ast.Dict) else node.elts
            return all(fresh_boxable(value) for value in values)
        return isinstance(node, ast.Constant) or _truth_kind(node, facts) in (
            "int", "float", "str", "bool", "none", "bytes")

    def dynamic_attribute_target(node: ast.Assign) -> Optional[ast.Attribute]:
        if len(node.targets) != 1:
            return None
        target = node.targets[0]
        return target if isinstance(target, ast.Attribute) and dynamic(target.value) else None

    # A local map only updated and then stored on a dynamic receiver can keep its
    # identity in the runtime from allocation onward. The native map ABI is kept
    # for every other use of the map.
    map_declarations = {
        binding: stmt for stmt, _, binding in assignments
        if isinstance(stmt, ast.AnnAssign) and binding in any_dict_bindings
        and len(table.bindings[binding].sites) == 1 and not table.bindings[binding].captured
        and isinstance(stmt.value, ast.Dict) and not stmt.value.keys
    }
    if map_declarations:
        loads: Dict[int, Set[int]] = {}
        handled: Dict[int, Set[int]] = {}
        stores: Set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                binding = getattr(node, "_binding", None)
                if binding in map_declarations:
                    loads.setdefault(binding, set()).add(id(node))
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and node.func.attr == "update" and isinstance(node.func.value, ast.Name)
                  and not node.keywords and not any(isinstance(a, ast.Starred) for a in node.args)):
                binding = getattr(node.func.value, "_binding", None)
                if binding in map_declarations:
                    handled.setdefault(binding, set()).add(id(node.func.value))
            elif isinstance(node, ast.Assign) and isinstance(node.value, ast.Name):
                binding = getattr(node.value, "_binding", None)
                if binding in map_declarations and dynamic_attribute_target(node) is not None:
                    handled.setdefault(binding, set()).add(id(node.value))
                    stores.add(binding)
        for binding in stores:
            if loads[binding] == handled[binding]:
                stmt = map_declarations[binding]
                stmt.annotation = _annotation_node("Any", stmt.annotation)
                stmt.value = _runtime_call("empty_dict", [], stmt)
                any_dict_bindings.remove(binding)
                dynamic_bindings.add(binding)

    called_attributes = {id(n.func) for n in ast.walk(tree)
                         if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    unpack_nodes = {id(node) for node, _ in unpackings
                    if dynamic(node.iter if isinstance(node, ast.For) else node.value)
                    or isinstance(node, ast.For) and any_list(node.iter)}
    reserved_names = {b.name for b in table.bindings}

    def unpack(value: ast.expr, target: ast.expr) -> ast.expr:
        count = ast.copy_location(ast.Constant(value=len(target.elts)), target)
        call = _runtime_call("unpack", [value, count], value)
        call._api = "__pyrt__.unpack"
        return call

    class Lower(ast.NodeTransformer):
        @staticmethod
        def external_value(path: str, node: ast.expr) -> ast.expr:
            name = ast.copy_location(ast.Constant(value=path), node)
            result = _runtime_call("untranslated_import", [name], node)
            result._api = "__pyrt__.untranslated_import"
            return result

        def visit_Name(self, node: ast.Name) -> ast.AST:
            if isinstance(node.ctx, ast.Load):
                path = _qualified_import(node, external_imports)
                if path:
                    return self.external_value(path, node)
            return node

        def visit_IfExp(self, node: ast.IfExp) -> ast.AST:
            was_dynamic = dynamic(node)
            self.generic_visit(node)
            if was_dynamic:
                node.body = node.body if dynamic(node.body) else _deep_box(node.body)
                node.orelse = node.orelse if dynamic(node.orelse) else _deep_box(node.orelse)
                node._dynamic = True
            return node

        def visit_UnaryOp(self, node: ast.UnaryOp) -> ast.AST:
            self.generic_visit(node)
            if isinstance(node.op, ast.Not):
                node.operand = truth(node.operand)
            return node

        def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
            if isinstance(node.ctx, ast.Load):
                kind, members = enum_type(node.value)
                if members and kind == "class" and node.attr in members:
                    self.generic_visit(node)
                    node._api = "__py2v__.enum_constant"
                    return node
                if members and kind == "instance" and node.attr in ("name", "value"):
                    self.generic_visit(node)
                    node._api = "__py2v__.enum_" + node.attr
                    node._runtime_annotation = "string" if node.attr == "name" else "int"
                    return node
            if isinstance(node.ctx, ast.Load):
                path = _qualified_import(node, external_imports)
                if path:
                    return self.external_value(path, node)
            self.generic_visit(node)
            if isinstance(node.ctx, ast.Load) and held_field(node):
                node._runtime_annotation = "Any"  # the backend's declared type of the field
            if (isinstance(node.ctx, ast.Load) and id(node) not in called_attributes
                    and dynamic(node.value) and not getattr(node, "_api", "")):
                name = ast.copy_location(ast.Constant(value=node.attr), node)
                call = _runtime_call("getattr", [node.value, name], node)
                call._api = "builtins.getattr"
                return call
            return node

        def visit_Subscript(self, node: ast.Subscript) -> ast.AST:
            kind, members = enum_type(node.value)
            self.generic_visit(node)
            if (isinstance(node.ctx, ast.Load) and members and kind == "class"
                    and isinstance(node.value, (ast.Name, ast.Attribute))
                    and isinstance(node.slice, ast.expr) and _truth_kind(node.slice, facts) == "str"):
                call = ast.copy_location(ast.Call(func=node.value, args=[node.slice],
                                                 keywords=[]), node)
                call._api = "__py2v__.enum_lookup"
                call._runtime_annotation = _unparse_expr(node.value)
                return call
            if (isinstance(node.ctx, ast.Load) and isinstance(node.slice, ast.Tuple)
                    and any(isinstance(axis, ast.Slice) for axis in node.slice.elts)):
                return node  # keep the backend's explicit multi-axis refusal
            if (isinstance(node.value, ast.Name) and not dynamic(node.value)
                    and getattr(node.value, "_binding", None) in text_key_dicts
                    and isinstance(node.slice, ast.expr) and dynamic(node.slice)):
                # A runtime value as the key of such a dict: Python's lookup when it is text.
                node.slice = _runtime_call("to_str", [node.slice], node.slice)
                node.slice._dynamic = False
                return node
            if (isinstance(node.ctx, ast.Load) and dynamic(node.value)
                    and not isinstance(node.slice, ast.Slice)):
                return _runtime_call("item_at", [node.value, boxed(node.slice)], node)
            if (isinstance(node.ctx, ast.Load) and dynamic(node.value)
                    and isinstance(node.slice, ast.Slice) and node.slice.step is None):
                nothing = ast.copy_location(ast.Constant(value=None), node)
                bounds = [_runtime_call("box", [bound if bound is not None else nothing], node)
                          for bound in (node.slice.lower, node.slice.upper)]
                return _runtime_call("slice_of", [node.value] + bounds, node)
            if (may_handle_index_error and isinstance(node.ctx, ast.Load)
                    and not isinstance(node.slice, ast.Slice)
                    and _truth_kind(node.value, facts) == "str"
                    and _truth_kind(node.slice, facts) in ("int", "bool")):
                index = node.slice
                if _truth_kind(index, facts) == "bool":
                    index = ast.copy_location(ast.IfExp(test=index, body=ast.Constant(value=1),
                                                        orelse=ast.Constant(value=0)), index)
                return native_call("checked_text_index", [node.value, index], node, "string")
            return node

        def visit_Assign(self, node: ast.Assign) -> Union[ast.AST, List[ast.stmt]]:
            # `v[key] = item` where v is a value of unknown type
            target = node.targets[0] if len(node.targets) == 1 else None
            attribute = dynamic_attribute_target(node)
            attribute_store = attribute is not None and fresh_boxable(node.value)
            stores = (isinstance(target, ast.Subscript) and not isinstance(target.slice, ast.Slice)
                      and not (isinstance(target.slice, ast.Tuple)
                               and any(isinstance(axis, ast.Slice) for axis in target.slice.elts))
                      and dynamic(target.value))
            self.generic_visit(node)
            if attribute_store and attribute is not None:
                index = len(reserved_names)
                name = f"py2v_attr_value_{index}"
                while name in reserved_names:
                    index += 1
                    name = f"py2v_attr_value_{index}"
                reserved_names.add(name)
                destination = ast.copy_location(ast.Name(id=name, ctx=ast.Store()), node)
                source = ast.copy_location(ast.Name(id=name, ctx=ast.Load()), node)
                value = node.value if dynamic(node.value) else _deep_box(node.value)
                saved = ast.copy_location(ast.Assign(targets=[destination], value=value), node)
                field = ast.copy_location(ast.Constant(value=attribute.attr), attribute)
                call = _runtime_call("setattr", [attribute.value, field, source], node)
                call._api = "builtins.setattr"
                return [saved, ast.copy_location(ast.Expr(value=call), node)]
            if id(node) in unpack_nodes:
                node.value = unpack(node.value, target)
                value_locals.update(getattr(e, "_binding", None) for e in target.elts)
            if held_field(target) and not dynamic(node.value):
                # V makes the field's `Any` of a number or text itself, not of None or a list
                if isinstance(node.value, ast.BinOp) and isinstance(node.value.left, ast.List):
                    node.value.left.elts = [_deep_box(e) for e in node.value.left.elts]
                    node.value = _runtime_call("box", [node.value], node.value)
                elif isinstance(node.value, ast.List) or (
                        isinstance(node.value, ast.Constant) and node.value.value is None):
                    node.value = _deep_box(node.value)
            if (target is not None and isinstance(target, ast.Name)
                    and getattr(target, "_binding", None) in dynamic_bindings
                    and not dynamic(node.value) and boxable(node.value)):
                # a plain value given to a name that holds values of unknown type
                node.value = _deep_box(node.value)
            binding_id = getattr(target, "_binding", None) if isinstance(target, ast.Name) else None
            if binding_id in dynamic_bindings and binding_id not in declared_locals:
                declared_locals.add(binding_id)
                if runtime_result(node.value):
                    value_locals.add(binding_id)
            if not stores:
                return node
            item = node.value
            if not dynamic(item):
                item = _deep_box(item) if _is_display(item) else boxed(item)
            call = _runtime_call("set_index", [target.value, boxed(target.slice), item], node)
            return ast.copy_location(ast.Expr(value=call), node)

        def visit_FormattedValue(self, node: ast.FormattedValue) -> ast.AST:
            self.generic_visit(node)
            if dynamic(node.value) and node.format_spec is None and node.conversion in (-1, 115):
                # `{x}` is Python's text of a runtime value, as `str(x)` and `print(x)` are
                node.value = _runtime_call("str", [node.value], node.value)
            return node

        def visit_AugAssign(self, node: ast.AugAssign) -> ast.AST:
            binding_id = getattr(node.target, "_binding", None)
            if not ((binding_id in mixed and binding_id in dynamic_bindings) or (
                    held_field(node.target) and not _is_display(node.value)
                    and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod)))):
                return self.generic_visit(node)
            # the runtime's arithmetic on a local or field that holds runtime values (a list
            # written out would grow the list in place, which the runtime's `+` does not)
            read = copy.deepcopy(node.target)
            read.ctx = ast.Load()
            value = ast.copy_location(ast.BinOp(left=read, op=node.op, right=node.value), node)
            return self.visit(ast.copy_location(ast.Assign(targets=[node.target], value=value), node))

        def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
            was_dynamic = dynamic(node)
            self.generic_visit(node)
            if isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod)):
                if dynamic(node.left) and known(node.right):
                    node.right = boxed(node.right)
                    node._dynamic = True
                elif dynamic(node.right) and known(node.left):
                    node.left = boxed(node.left)
                    node._dynamic = True
            if was_dynamic:
                node._dynamic = True
            arithmetic = {ast.Add: "plus", ast.Sub: "minus", ast.Mult: "times",
                          ast.Div: "over", ast.FloorDiv: "floor_div",
                          ast.Mod: "modulo"}.get(type(node.op))
            if (arithmetic and getattr(node, "_dynamic", False)
                    and (valued(node.left) or runtime_result(node.right))
                    and all(dynamic(side) for side in (node.left, node.right))):
                # what a runtime call gives is not the file's `Any`, whose operators V
                # would use: the runtime does the arithmetic
                return _runtime_call(arithmetic, [node.left, node.right], node)
            return node

        def visit_BoolOp(self, node: ast.BoolOp) -> ast.AST:
            chosen = chosen_value(node)
            lazy = all(isinstance(v, (ast.Name, ast.Constant)) for v in node.values[:-1])
            self.generic_visit(node)
            if not chosen:
                return node
            if lazy:
                result = node.values[-1]
                if not dynamic(result):
                    result = _deep_box(result)
                for value in reversed(node.values[:-1]):
                    selected = value if dynamic(value) else _deep_box(value)
                    test = _runtime_call("truth", [selected], value)
                    if isinstance(node.op, ast.Or):
                        result = ast.IfExp(test=test, body=copy.deepcopy(selected), orelse=result)
                    else:
                        result = ast.IfExp(test=test, body=result, orelse=copy.deepcopy(selected))
                    ast.copy_location(result, node)
                    result._dynamic = True
                return result
            name = "either" if isinstance(node.op, ast.Or) else "both"
            result = node.values[0]
            for value in node.values[1:]:
                other = value if dynamic(value) else _deep_box(value)
                result = _runtime_call(name, [result, other], node)
            return result

        def visit_Compare(self, node: ast.Compare) -> ast.AST:
            self.generic_visit(node)
            if len(node.ops) != 1:
                return node
            left, right = node.left, node.comparators[0]
            if (isinstance(node.ops[0], (ast.Eq, ast.NotEq))
                    and _truth_kind(left, facts) == _truth_kind(right, facts) == "set"
                    and not dynamic(left) and not dynamic(right)):
                call = native_call("set_equal", [left, right], node, "bool")
                if isinstance(node.ops[0], ast.NotEq):
                    return ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=call), node)
                return call
            if not (dynamic(left) or dynamic(right)):
                return node
            if isinstance(node.ops[0], (ast.Is, ast.IsNot)):
                value = (left if isinstance(right, ast.Constant) and right.value is None
                         else right if isinstance(left, ast.Constant) and left.value is None
                         else None)
                if value is not None:
                    call = _runtime_call("is_none", [value], node)
                else:
                    call = _runtime_call("same_object", [boxed(left), boxed(right)], node)
                if isinstance(node.ops[0], ast.IsNot):
                    return ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=call), node)
                return call
            if isinstance(node.ops[0], (ast.Eq, ast.NotEq)):
                call = _runtime_call("eq", [boxed(left), boxed(right)], node)
                if isinstance(node.ops[0], ast.NotEq):
                    return ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=call), node)
                return call
            if isinstance(node.ops[0], (ast.In, ast.NotIn)):
                call = _runtime_call("has", [boxed(right), boxed(left)], node)
                call._dynamic = False
                if isinstance(node.ops[0], ast.NotIn):
                    return ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=call), node)
                return call
            if isinstance(node.ops[0], (ast.Lt, ast.LtE, ast.Gt, ast.GtE)):
                node.left = boxed(left)
                node.comparators = [boxed(right)]
                if valued(node.left):
                    # V finds the ordering of the file's `Any`, not of the runtime's own type
                    node.left = native_call("any_value", [node.left], node.left, "Any")
                    node.left._dynamic = True
            return node

        def set_membership_aggregate(self, node: ast.Call) -> None:
            # any/all of total builtin integer membership tests cannot observe set order.
            if (has_star_import or not isinstance(node.func, ast.Name)
                    or node.func.id not in ("any", "all") or node.keywords
                    or getattr(node.func, "_binding", None) is not None or len(node.args) != 1
                    or not isinstance(node.args[0], ast.GeneratorExp)):
                return
            generator = node.args[0]
            if len(generator.generators) != 1 or not isinstance(generator.elt, ast.Compare):
                return
            loop = generator.generators[0]
            test = generator.elt
            if (loop.is_async or loop.ifs or not isinstance(loop.target, ast.Name)
                    or not isinstance(loop.iter, ast.Name) or len(test.ops) != 1
                    or not isinstance(test.ops[0], (ast.In, ast.NotIn))
                    or not isinstance(test.comparators[0], ast.Name)
                    or test.comparators[0].id != loop.iter.id
                    or getattr(test.comparators[0], "_binding", None)
                    != getattr(loop.iter, "_binding", None)):
                return
            type_id = getattr(loop.iter, "_type", None)
            if type_id is None:
                return
            typ = facts.types[type_id]
            if typ["k"] != "set" or facts.types[typ["elem"]]["k"] != "int":
                return

            def integer(expr: ast.expr) -> bool:
                if isinstance(expr, (ast.Name, ast.Constant)):
                    return _truth_kind(expr, facts) == "int"
                return (isinstance(expr, ast.BinOp) and isinstance(expr.op, (ast.Add, ast.Sub))
                        and integer(expr.left) and integer(expr.right))

            if integer(test.left):
                loop._set_order_independent = True

        def visit_Call(self, node: ast.Call) -> ast.AST:
            external = _qualified_import(node.func, external_imports)
            if external:
                # Callee lookup fails before Python evaluates its arguments.
                return self.external_value(external, node)
            if (isinstance(node.func, ast.Name) and node.func.id == "map"
                    and getattr(node.func, "_binding", None) is None
                    and len(node.args) == 2 and not node.keywords
                    and isinstance(node.args[0], ast.Name) and node.args[0].id == "repr"
                    and getattr(node.args[0], "_binding", None) is None
                    and not has_star_import):
                node.args[0]._api = "builtins.repr"
            if id(node) in empty_sets:
                arguments = ast.copy_location(ast.List(elts=[], ctx=ast.Load()), node)
                call = _runtime_call("new_set", [arguments], node)
                call._api = "__pyrt__.new_set"
                return _runtime_call("box", [call], node)
            is_method = dynamic_method_call(node)
            is_dict_get = any_dict_get(node)
            is_native_list_index = (
                isinstance(node.func, ast.Attribute) and node.func.attr == "index"
                and len(node.args) == 1 and not node.keywords
                and not isinstance(node.args[0], ast.Starred)
                and not getattr(node.func.value, "_ref_vtype", "")
                and not dynamic(node.func.value) and _truth_kind(node.func.value, facts) == "list")
            is_value_join = (isinstance(node.func, ast.Attribute) and node.func.attr == "join"
                             and len(node.args) == 1 and not node.keywords
                             and not isinstance(node.args[0], ast.Starred)
                             and _truth_kind(node.func.value, facts) == "str"
                             and (dynamic(node.args[0]) or any_list(node.args[0])
                                  or _truth_kind(node.args[0], facts) == "str"))
            join_plain = is_value_join and not dynamic(node.args[0])
            is_callable = (not isinstance(node.func, ast.Attribute) and dynamic(node.func)
                           and not node.keywords and not any(isinstance(a, ast.Starred) for a in node.args))
            self.set_membership_aggregate(node)
            self.generic_visit(node)
            if (isinstance(node.func, ast.Name)
                    and getattr(node.func, "_binding", None) is None and not has_star_import
                    and not any(isinstance(arg, ast.Starred) for arg in node.args)):
                if node.func.id == "pow":
                    if len(node.args) == 3 and not node.keywords:
                        node._api = "__py2v__.modular_pow"
                    elif node.keywords and len(node.args) + len(node.keywords) == 3:
                        parameters = ("base", "exp", "mod")
                        supplied = dict(zip(parameters, node.args))
                        for keyword in node.keywords:
                            if keyword.arg not in parameters or keyword.arg in supplied:
                                break
                            supplied[keyword.arg] = keyword.value
                        if len(supplied) == 3:
                            source_order = list(parameters[:len(node.args)]) + [
                                keyword.arg for keyword in node.keywords]
                            pure = all(isinstance(value, (ast.Constant, ast.Name)) or
                                       (isinstance(value, ast.UnaryOp)
                                        and isinstance(value.op, (ast.USub, ast.UAdd))
                                        and isinstance(value.operand, ast.Constant))
                                       for value in supplied.values())
                            if source_order == list(parameters) or pure:
                                node.args = [supplied[param] for param in parameters]
                                node.keywords = []
                                node._api = "__py2v__.modular_pow"
                            else:
                                node._api = "__py2v__.unsupported_keyword_evaluation_order"
                if (node.func.id == "sum" and node.args and isinstance(node.args[0], ast.List)
                        and all(isinstance(e, ast.Constant) and type(e.value) in (bool, int, float)
                                for e in node.args[0].elts)
                        and any(type(e.value) is float for e in node.args[0].elts)):
                    node.args[0]._numeric_sum_display = True
                    node._runtime_annotation = "float"
                if (node.func.id == "format" and len(node.args) == 2 and not node.keywords
                        and isinstance(node.args[1], ast.Constant)
                        and isinstance(node.args[1].value, str)
                        and node.args[1].value.endswith(("b", "o", "x", "X"))):
                    node._api = "__py2v__.format_radix"
                if node.func.id == "int":
                    if (len(node.args) == 1 and len(node.keywords) == 1
                            and node.keywords[0].arg == "base"):
                        node.args.append(node.keywords[0].value)
                        node.keywords.clear()
                    if len(node.args) == 2 and not node.keywords:
                        node._api = "__py2v__.int_base"
                    elif (len(node.args) == 1 and not node.keywords
                          and (_truth_kind(node.args[0], facts) == "str"
                               or getattr(node.args[0], "_argv_item", False))):
                        node._api = "__py2v__.int_text"
                if (node.func.id == "float" and len(node.args) == 1 and not node.keywords
                        and _is_float_text(node.args[0])):
                    node._api = "__py2v__.float_text"
            if (isinstance(node.func, ast.Attribute) and node.func.attr in list_refs.SET_ALGEBRA_METHODS
                    and not getattr(node, "_api", "") and not dynamic(node.func.value)
                    and not getattr(node.func.value, "_ref_vtype", "")
                    and _truth_kind(node.func.value, facts) == "set"):
                # A set is a deduplicated V array; a generated helper does its algebra.
                node._api = f"__py2v__.set_{node.func.attr}"
                if _truth_kind(node, facts) == "set":
                    source = getattr(node.func.value, "_type", None)
                    entry = facts.types[source] if source is not None else {}
                    if entry.get("k") == "set":
                        item = facts.types[entry["elem"]]["k"]
                        if item in ("int", "str", "float"):
                            node._runtime_annotation = {"int": "[]int", "float": "[]f64", "str": "[]string"}[item]
            mark_integer_key_max(node)
            if is_native_list_index and isinstance(node.func, ast.Attribute):
                return native_call("native_list_index", [node.func.value, node.args[0]], node, "int")
            # Method lowering can change a native optional-string result to Value.
            if ((isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "pyrt"
                    and node.func.attr == "has_text" and len(node.args) == 1
                    or getattr(node, "_api", "") == "__py2v__.optional_truth")
                    and getattr(node.args[0], "_api", "") == "__pyrt__.call_method"):
                return _runtime_call("truth", node.args[:1], node)
            if is_value_join and isinstance(node.func, ast.Attribute):
                iterable = (_runtime_call("box", [node.args[0]], node)
                            if join_plain else node.args[0])
                call = _runtime_call("join", [boxed(node.func.value), iterable], node)
                call._api = "__pyrt__.join"
                result = _runtime_call("to_str", [call], node)
                result._dynamic = False
                for name in ("_type", "_assumed"):
                    if hasattr(node, name):
                        setattr(result, name, getattr(node, name))
                return result
            if (isinstance(node.func, ast.Name) and node.func.id == "isinstance"
                    and getattr(node.func, "_binding", None) is None
                    and len(node.args) == 2 and not node.keywords and dynamic(node.args[0])
                    and not getattr(node, "_subject_class", "")
                    and not any(scope.has_star_import for scope in table.scopes)):
                classes = node.args[1].elts if isinstance(node.args[1], ast.Tuple) else [node.args[1]]
                plain = ("int", "bool", "float", "str", "bytes", "list", "dict", "tuple", "set", "frozenset")
                names: list[ast.expr] = []
                seen: set[str] = set()
                for cls in classes:
                    if (not isinstance(cls, ast.Name) or cls.id not in plain
                            or getattr(cls, "_binding", None) is not None):
                        break
                    if cls.id not in seen:
                        names.append(ast.copy_location(ast.Constant(value=cls.id), cls))
                        seen.add(cls.id)
                    if cls.id == "int" and "bool" not in seen:
                        names.append(ast.copy_location(ast.Constant(value="bool"), cls))
                        seen.add("bool")
                else:
                    # Ask the runtime once, including for a tuple of classes. Python bool
                    # is an int too; V's bool and integer variants are disjoint.
                    type_name = _runtime_call("type_name", [node.args[0]], node)
                    if not names:
                        return ast.copy_location(ast.Compare(left=type_name, ops=[ast.Eq()],
                            comparators=[ast.copy_location(ast.Constant(value=""), node)]), node)
                    return ast.copy_location(ast.Compare(left=type_name, ops=[ast.In()],
                        comparators=[ast.copy_location(ast.List(elts=names, ctx=ast.Load()), node)]), node)
            if is_dict_get and isinstance(node.func, ast.Attribute):
                default = node.args[1] if len(node.args) == 2 else ast.copy_location(
                    ast.Constant(value=None), node)
                return _runtime_call("map_get", [node.func.value, node.args[0],
                                                 _deep_box(default)], node)
            if is_callable:
                args = [a if dynamic(a) or not fresh_boxable(a)
                        else _runtime_call("box", [a], a) for a in node.args]
                arguments = ast.copy_location(ast.List(elts=args, ctx=ast.Load()), node)
                call = _runtime_call("call", [node.func, arguments], node)
                call._api = "__pyrt__.call"
                return call
            if is_method:
                name = ast.copy_location(ast.Constant(value=node.func.attr), node)
                args = [a if dynamic(a) else _runtime_call("box", [a], a) for a in node.args]
                if node.func.attr not in _builtin_method_names():
                    args = [a if dynamic(a) or not fresh_boxable(a)
                            else _runtime_call("box", [a], a) for a in node.args]
                    method = _runtime_call("getattr", [node.func.value, name], node)
                    method._api = "builtins.getattr"
                    arguments = ast.copy_location(ast.List(elts=args, ctx=ast.Load()), node)
                    call = _runtime_call("call", [method, arguments], node)
                    call._api = "__pyrt__.call"
                    return call
                arguments = ast.copy_location(ast.List(elts=args, ctx=ast.Load()), node)
                call = _runtime_call("call_method", [node.func.value, name, arguments], node)
                call._api = "__pyrt__.call_method"
                return call
            if isinstance(node.func, ast.Name) and not node.keywords:
                list_flags = any_list_parameters.get(getattr(node.func, "_binding", None), [])
                for flag, arg in zip(list_flags, node.args):
                    if flag and isinstance(arg, ast.List):
                        arg.elts = [_deep_box(e) if _is_display(e) and fresh_boxable(e)
                                    else e for e in arg.elts]
                holds_values = any_dict_parameters.get(getattr(node.func, "_binding", None), [])
                for flag, arg in zip(holds_values, node.args):
                    if flag and isinstance(arg, ast.Dict) and _is_display(arg):
                        # the dict holds runtime values: a display inside it is one too
                        arg.values = [_deep_box(v) if _is_display(v) else v for v in arg.values]
                flags = dynamic_functions.get(getattr(node.func, "_binding", None))
                if flags is not None and len(node.args) <= len(flags):
                    # A list or dict has no automatic conversion to the runtime value
                    node.args = [_deep_box(a) if flags[i] and (_is_display(a) or (
                                     isinstance(a, ast.Constant) and a.value is None))
                                 else boxed(a) if flags[i] and container(a) else a
                                 for i, a in enumerate(node.args)]
                if (node.func.id == "print" and getattr(node.func, "_binding", None) is None):
                    node.args = [_runtime_call("str", [a], a) if dynamic(a) else a
                                 for a in node.args]
                    node.args = [_runtime_call("str", [_runtime_call("box", [a], a)], a)
                                 if any_list(a) and not (
                                     isinstance(a, ast.Call) and isinstance(a.func, ast.Name)
                                     and getattr(a.func, "_binding", None) in native_int_list_functions)
                                 else a for a in node.args]
            if (isinstance(node.func, ast.Attribute) and node.func.attr == "append"
                    and len(node.args) == 1 and not node.keywords and dynamic(node.args[0])
                    and getattr(node.func.value, "_binding", None) in list_sinks):
                node.args = [converted(node.args[0], list_sinks[node.func.value._binding])]
            if (isinstance(node.func, ast.Attribute) and node.func.attr == "append"
                    and any_list(node.func.value) and len(node.args) == 1
                    and not node.keywords and sequence(node.args[0])
                    and not dynamic(node.args[0])):
                node.args = [_runtime_call("box", [node.args[0]], node.args[0])]
            if (isinstance(node.func, ast.Name) and node.func.id == "len"
                    and getattr(node.func, "_binding", None) is None
                    and len(node.args) == 1 and not node.keywords):
                if dynamic(node.args[0]):
                    return _runtime_call("length", [node.args[0]], node)
                if _truth_kind(node.args[0], facts) == "str":
                    return native_call("text_length", [node.args[0]], node, "int")
            if (isinstance(node.func, ast.Name) and node.func.id == "str"
                    and getattr(node.func, "_binding", None) is None
                    and len(node.args) == 1 and not node.keywords and dynamic(node.args[0])):
                # `str(x)` of a runtime value is Python's text of it, not V's
                return _runtime_call("str", [node.args[0]], node)
            if (isinstance(node.func, ast.Name) and node.func.id == "bool"
                    and getattr(node.func, "_binding", None) is None
                    and len(node.args) == 1 and not node.keywords and dynamic(node.args[0])):
                return _runtime_call("truth", [node.args[0]], node)
            if not any(isinstance(arg, ast.Starred) for arg in node.args):
                params = call_parameters(node.func)
                own = getattr(node.func, "_binding", None) in typed_parameters
                for i, (_, converter) in enumerate(params[:len(node.args)]):
                    node.args[i] = checked_argument(node.args[i], converter, own)
                by_name = dict(params)
                for kw in node.keywords:
                    kw.value = checked_argument(kw.value, by_name.get(kw.arg, ""), own)
            return node

        def visit_For(self, node: ast.For) -> ast.AST:
            set_order = _truth_kind(node.iter, facts) == "set"
            if dynamic(node.iter) or id(node) in unpack_nodes:
                # what `pyrt.elements` and `pyrt.unpack` give are `pyrt.Value`
                value_locals.update(getattr(e, "_binding", None)
                                    for e in getattr(node.target, "elts", [node.target]))
            self.generic_visit(node)
            if set_order:
                node.iter = native_call("unsupported_set_iteration", [node.iter], node.iter, "")
            elif dynamic(node.iter):
                node.iter = _runtime_call("elements", [node.iter], node.iter)
            if id(node) in unpack_nodes:
                number = 0
                while f"py2v_dynamic_iter_{number}" in reserved_names:
                    number += 1
                name = f"py2v_dynamic_iter_{number}"
                reserved_names.add(name)
                item = ast.copy_location(ast.Name(id=name, ctx=ast.Load()), node.target)
                item._dynamic = True
                assignment = ast.copy_location(
                    ast.Assign(targets=[node.target], value=unpack(item, node.target)), node.target)
                node.target = ast.copy_location(ast.Name(id=name, ctx=ast.Store()), node.target)
                node.body.insert(0, assignment)
            return node

        def visit_comprehension(self, node: ast.comprehension) -> ast.AST:
            set_order = (_truth_kind(node.iter, facts) == "set"
                         and not getattr(node, "_set_order_independent", False))
            self.generic_visit(node)
            if set_order:
                node.iter = native_call("unsupported_set_iteration", [node.iter], node.iter, "")
            elif dynamic(node.iter):
                node.iter = _runtime_call("elements", [node.iter], node.iter)
                node.iter._dynamic = False
            return node

    def truth(node: ast.expr) -> ast.expr:
        if getattr(node, "_api", "") == "__py2v__.optional_truth" and dynamic(node.args[0]):
            node = node.args[0]  # a runtime value: the runtime's test below
        if isinstance(node, ast.BoolOp):
            node.values = [truth(v) for v in node.values]
            return node
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            node.operand = truth(node.operand)
            return node
        represented = getattr(node, "_represented", None)
        storage_dynamic = (represented is not None
                           and facts.types[represented]["k"] == "dynamic"
                           and not any(isinstance(n, ast.Name)
                                       and getattr(n, "_binding", None) in native_maps
                                       for n in ast.walk(node)))
        if optional_value(node):
            return _runtime_call("truth_option", [node], node)
        if dynamic(node) or storage_dynamic:
            return _runtime_call("truth", [node], node)
        return node

    # Truth tests first: they look at names and subscripts as written.
    context = AnalysisContext(table=table, facts=facts)
    native_maps = {getattr(n.target, "_binding", None) for n in ast.walk(tree)
                   if isinstance(n, ast.AnnAssign) and context.native_map_annotation(n)}
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.IfExp, ast.Assert)):
            if not any(isinstance(n, ast.NamedExpr) for n in ast.walk(node.test)):
                node.test = truth(node.test)
        elif isinstance(node, ast.comprehension):
            node.ifs = [test if any(isinstance(n, ast.NamedExpr) for n in ast.walk(test))
                        else truth(test) for test in node.ifs]
    try:
        Lower().visit(tree)
    except RecursionError:
        # An expression nested hundreds deep (a sum of 400 terms): left as written.
        pass

    # A value of unknown type returned from a function declared as returning a plain type
    # is converted there, with Python's TypeError if it is something else.
    converters = {"int": "to_int", "float": "to_float", "str": "to_str", "bool": "to_bool"}

    def own_returns(fn: ast.AST) -> List[ast.Return]:
        found: List[ast.Return] = []
        pending = list(ast.iter_child_nodes(fn))
        while pending:
            node = pending.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                continue
            if isinstance(node, ast.Return):
                found.append(node)
            pending.extend(ast.iter_child_nodes(node))
        return found

    # A list or dict written out, returned from a function whose result is a value of
    # unknown type, is that value: V makes one of a number or text by itself, not of these.
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef) and getattr(fn, "_binding", None) in dynamic_returning:
            for ret in own_returns(fn):
                if (fn.returns is not None and _unparse_expr(fn.returns) in (
                        "Any", "object", "typing.Any") and ret.value is not None
                        and not fresh_boxable(ret.value)):
                    continue
                if ret.value is not None and (_is_display(ret.value) or (
                        isinstance(ret.value, ast.Constant) and ret.value.value is None)):
                    ret.value = _deep_box(ret.value)

    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.returns is None:
            continue
        convert = converters.get(_unparse_expr(fn.returns), "")
        if not convert:
            continue
        for ret in own_returns(fn):
            if ret.value is not None and getattr(ret.value, "_dynamic", False):
                ret.value = _runtime_call(convert, [ret.value], ret.value)
                ret.value._dynamic = False
            elif ret.value is not None and dynamic(ret.value) and _unparse_expr(fn.returns) in sinks:
                # a name, an item or a field holding a runtime value
                ret.value = converted(ret.value, sinks[_unparse_expr(fn.returns)])


def _constant_display(node: ast.AST, constants: set, bound: Optional[frozenset] = None,
                      facts: Optional[Any] = None) -> bool:
    """Whether a value is built only from literals and names of module constants.

    With `bound`, the comprehension targets in scope, the value may also be computed: it may
    compare, call the builtins `_constant_call` accepts and build a list or dict by a
    comprehension over constants; its runtime calls are pure (`_pure_api`), and its
    operations raise nothing."""
    def part(child: ast.AST) -> bool:
        return _constant_display(child, constants, bound, facts)

    if getattr(node, "_frozen_literal", False):
        return True
    if isinstance(node, ast.Constant):
        return not isinstance(node.value, (bytes, complex)) and node.value is not Ellipsis
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return bool(node.elts) and all(part(e) for e in node.elts)
    if isinstance(node, ast.Dict):
        return bool(node.keys) and all(k is not None and part(k) for k in node.keys) and all(
            part(v) for v in node.values)
    if isinstance(node, ast.UnaryOp):
        return part(node.operand)
    if isinstance(node, ast.BinOp):
        return part(node.left) and part(node.right) and (
            bound is None or _safe_operation(node.op, node.left, node.right, facts))
    if isinstance(node, ast.Name):
        binding = getattr(node, "_binding", None)
        return binding in constants or node.id == "__name__" or (
            bound is not None and binding in bound)
    if isinstance(node, ast.Call) and getattr(node, "_api", "") and not node.keywords and (
            bound is None or _pure_api(node)):
        # a runtime library object made once from constants: `logging.getLogger(__name__)`
        return all(part(a) for a in node.args)
    if bound is None:
        return False
    scalars = ("int", "float", "str", "bool")
    if isinstance(node, ast.Compare):
        # V compares a tuple with a list, or two sets, as the lists of their elements
        operands = [node.left] + node.comparators
        return all(map(part, operands)) and all(
            _flat_kind(left, facts) in scalars and (isinstance(op, (ast.In, ast.NotIn)) or (
                _flat_kind(right, facts) in scalars))
            for op, left, right in zip(node.ops, operands, operands[1:]))
    if isinstance(node, (ast.BoolOp, ast.IfExp)):
        # one type for every choice
        return _flat_kind(node, facts) in scalars and all(
            part(child) for child in ast.iter_child_nodes(node) if isinstance(child, ast.expr))
    if isinstance(node, (ast.ListComp, ast.DictComp)):
        return _constant_comprehension(node, constants, bound, facts)
    return isinstance(node, ast.Call) and _constant_call(node, constants, bound, facts)


# Builtins a computed module constant may call: they print nothing, and `_constant_call`
# accepts only arguments for which they raise nothing.
_CONSTANT_BUILTINS = frozenset(("abs", "chr", "float", "int", "len", "list", "max", "min", "ord",
                                "pow", "round", "set", "sorted", "str", "sum", "tuple"))


def _constant_call(node: ast.Call, constants: set, bound: frozenset, facts: Optional[Any]) -> bool:
    """A builtin call in a computed module constant, with arguments for which it cannot raise."""
    func, args = node.func, node.args
    if (not isinstance(func, ast.Name) or func.id not in _CONSTANT_BUILTINS or node.keywords
            or getattr(func, "_binding", None) is not None
            or any(isinstance(a, ast.Starred) for a in args)
            or not all(_constant_display(a, constants, bound, facts) for a in args)):
        return False
    name, count = func.id, len(args)
    if name == "abs":
        if count != 1:
            return False
        kind = _flat_kind(args[0], facts)
        if kind == "int":
            # math.abs(i64_min) silently wraps in V; names can also hold that value.
            value = _literal_number(args[0])
            return type(value) is int and -(2**63 - 1) <= value < 2**63
        return kind in ("float", "bool")
    if name in ("int", "float"):
        # never a string, which may not be a number
        return count == 1 and _flat_kind(args[0], facts) in ("int", "float", "bool") and (
            name == "float" or _native_int(args[0], facts))
    if name == "str":
        # V spells the parts of a container its own way: `[true]`, a tuple in brackets
        return count == 1 and _flat_kind(args[0], facts) in ("int", "float", "bool", "str")
    if name == "pow":
        return count == 2 and _safe_operation(ast.Pow(), args[0], args[1], facts)
    if name in ("min", "max"):
        # one argument has to be a display, which is never empty here
        return count > 1 or count == 1 and isinstance(args[0], (ast.List, ast.Tuple, ast.Set))
    if name == "ord":
        return count == 1 and isinstance(args[0], ast.Constant) and isinstance(
            args[0].value, str) and len(args[0].value) == 1
    if name == "chr":
        code = _literal_number(args[0]) if count == 1 else None
        # V turns an unpaired surrogate into U+FFFD, where Python keeps it (and stops printing it)
        return isinstance(code, int) and 0 <= code < 0x110000 and not 0xD800 <= code <= 0xDFFF
    if name == "round" and count == 1:
        return _native_int(args[0], facts)
    if name in ("len", "list", "set", "sorted", "sum", "tuple"):
        # each iterates its argument, which an int is not (`tuple(3)`); `sum` adds numbers only
        kind = _flat_kind(args[0], facts) if args else ""
        if kind not in ("str", "list", "tuple", "dict") or name == "sum" and (
                _item_kind(args[0], facts) not in ("int", "float", "bool") or count == 2
                and _flat_kind(args[1], facts) not in ("int", "float", "bool")):
            return False
    return count == 1 or count == 2 and name in ("round", "sum")


def _item_kind(node: ast.AST, facts: Optional[Any]) -> str:
    """The one kind inference gives the items of a list or tuple, or ""."""
    type_id = getattr(node, "_assumed", None)
    if type_id is None:
        type_id = getattr(node, "_type", None)
    if facts is None or type_id is None:
        return ""
    entry = facts.types[type_id]
    kinds = {facts.types[i]["k"] if i is not None else "" for i in entry.get("elems") or [
        entry.get("elem")]}
    return kinds.pop() if len(kinds) == 1 else ""


def _native_int(node: ast.AST, facts: Optional[Any]) -> bool:
    """Whether `int` or `round` of a number fits a V int: an int, or a written float within
    its range. V gives the limit for a float beyond it, where Python's int grows."""
    value = _literal_number(node)
    return _flat_kind(node, facts) in ("int", "bool") or isinstance(value, float) and (
        abs(value) < 2.0 ** 63)


def _constant_comprehension(node: Union[ast.ListComp, ast.DictComp], constants: set,
                            bound: frozenset, facts: Optional[Any]) -> bool:
    """A comprehension with one `for` over `range` of constants, or over a module constant
    that is a string, list, tuple or dict (or its `items()`, `keys()` or `values()`), whose
    parts are computed from constants and its own targets."""
    if len(node.generators) != 1:
        return False
    generator = node.generators[0]
    source, target = generator.iter, generator.target
    names = target.elts if isinstance(target, ast.Tuple) else [target]
    if generator.is_async or not all(isinstance(n, ast.Name) for n in names):
        return False
    source, kinds = _iterated_value(source)
    if isinstance(source, ast.Call) and isinstance(source.func, ast.Name) and (
            source.func.id == "range" and getattr(source.func, "_binding", None) is None):
        # a step of zero raises
        sources = source.args
        if source.keywords or not 1 <= len(sources) <= 3 or len(sources) == 3 and not (
                _literal_number(sources[2])):
            return False
    elif isinstance(source, ast.Name) and _flat_kind(source, facts) in kinds:
        sources = [source]
    else:
        return False
    inner = bound | {getattr(n, "_binding", None) for n in names}
    parts = [node.elt] if isinstance(node, ast.ListComp) else [node.key, node.value]
    if any(isinstance(p, (ast.IfExp, ast.BoolOp)) for part in parts for p in ast.walk(part)):
        # the backend types the elements by its own inference, which gives a choice no type
        return False
    return all(_constant_display(s, constants, bound, facts) for s in sources) and all(
        _constant_display(p, constants, inner, facts) for p in parts + generator.ifs)


def _iterated_value(source: ast.expr) -> Tuple[ast.expr, Tuple[str, ...]]:
    """What a comprehension iterates and the kinds it may have: a dict through `items()`,
    `keys()` or `values()`, a string through the `split("")` by which
    `_iterate_string_characters` states its characters, or else the source itself."""
    method = source.func.attr if isinstance(source, ast.Call) and isinstance(
        source.func, ast.Attribute) and not source.keywords else ""
    if method in ("items", "keys", "values") and not source.args:
        return source.func.value, ("dict",)
    if method == "split" and len(source.args) == 1 and isinstance(
            source.args[0], ast.Constant) and source.args[0].value == "":
        return source.func.value, ("str",)
    return source, ("str", "list", "tuple", "dict")


def _literal_number(node: ast.AST) -> Optional[Union[int, float]]:
    """The value of a written int or float, with its sign."""
    sign = 1
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        sign, node = (-1 if isinstance(node.op, ast.USub) else 1), node.operand
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return sign * node.value
    return None


def _safe_operation(op: ast.operator, left: ast.AST, right: ast.AST,
                    facts: Optional[Any]) -> bool:
    """An operation that cannot raise: a divisor, a shift count or the exponent of a base that
    may be zero or negative is a literal that rules the error, or a complex power, out, and
    the exponent of an int is written, which tells whether the power is an int or a float.
    A product is of numbers, or repeats a sequence a written number of times: V refuses to
    repeat one a negative number of times, where Python gives it empty."""
    amount = _literal_number(right)
    if isinstance(op, ast.Mult):
        numbers = ("int", "float", "bool")
        return _flat_kind(left, facts) in numbers and _flat_kind(right, facts) in numbers or any(
            isinstance(count, int) and count >= 0 for count in (_literal_number(left), amount))
    if isinstance(op, (ast.Div, ast.FloorDiv, ast.Mod)):
        return bool(amount)
    if isinstance(op, (ast.LShift, ast.RShift)):
        return isinstance(amount, int) and amount >= 0
    if isinstance(op, ast.Pow):
        base = _literal_number(left)
        return isinstance(amount, int) and amount >= 0 or base is not None and base > 0 and (
            amount is not None or isinstance(base, float))
    return True


def _flat_kind(node: ast.AST, facts: Optional[Any]) -> str:
    """The kind inference gives a value that is a number, string or bool, a tuple of ints, or
    a list or dict of numbers or strings, each of one known type; otherwise "". A function
    reading such a constant prints it as CPython does (not so a set, or a list of bools or
    tuples), and no alias can change a part of it."""
    type_id = getattr(node, "_assumed", None)
    if type_id is None:
        type_id = getattr(node, "_type", None)
    if facts is None or type_id is None:
        return ""
    entry = facts.types[type_id]
    kind = entry["k"]
    parts = {"tuple": entry.get("elems") or [None], "list": [entry.get("elem")],
             "dict": [entry.get("key"), entry.get("value")]}.get(kind)
    if parts is None:
        return kind if kind in ("int", "float", "str", "bool") else ""
    kinds = ("int",) if kind == "tuple" else ("int", "float", "str")
    return kind if all(p is not None and facts.types[p]["k"] in kinds for p in parts) else ""


def _v_spelling(name: str) -> str:
    return name.strip("_").lower()


_RUNTIME_ERROR_HELPERS = ("__py2v__.checked_text_index", "__py2v__.native_list_index",
                          "__py2v__.enum_lookup", "__py2v__.max_integer_key")
_VALUE_ERROR_HELPERS = ("__py2v__.int_base", "__py2v__.int_text", "__py2v__.modular_pow")
# Their ValueError is native only where caught, so they never decide the file's error mode.
_STRING_VALUE_ERROR_HELPERS = ("__py2v__.string_search_index", "__py2v__.string_split")


def _plan_error_propagation(tree: ast.Module, table: Optional[symbols.SymbolTable],
                            standalone: bool, facts: Optional[Any]) -> None:
    """Decide which functions return a V result, which calls pass their error on, and
    which `try` statements run their handlers.

    Stages 1 to 3 of the exception design, for straight-line code and `try` without
    `finally`. A call "can fail" when the runtime manifest says so, or when it calls by
    name a function of this file that this pass made fallible.

    - Outside every `try`, in a module-level function (not a method, generator, decorated
      function, or `main`): the function becomes fallible. The backend emits its body as
      `<name>_py` returning a result and each such call with `!`. A standalone entry
      point uses the same propagation up to its outermost error handler. The backend
      keeps a compatibility wrapper when some use still needs the original signature.
    - Inside the body of a `try` that has handlers and no `finally`: the call is guarded.
      The backend puts the body in a one-shot loop, leaves it at the first failing call,
      and then runs the handler whose classes match (`pyrt.caught`), else the `else`
      block. An error no handler takes is passed on where the function is fallible and
      ends the program elsewhere. A `try` whose body has its own `break` or `continue`,
      or no call that can fail, is left as it was.

    Comprehensions, lambdas and nested functions are not looked into."""
    if table is None:
        return
    api = _runtime_api()
    nodes = list(ast.walk(tree))
    # defaultdict and Counter answer any key: where one is named, trust only once-bound displays
    lenient = any(getattr(n, key, "") in ("defaultdict", "Counter", "DefaultDict")
                  for n in nodes for key in ("id", "attr", "name"))
    # Injecting the pyrt runtime import would collide with a Python binding of that name.
    # Fall back to master's map emission rather than changing otherwise correct code.
    # Only the program's own bindings count: the dynamic lowering adds loads of `pyrt`.
    runtime_name_shadowed = any(
        (isinstance(n, ast.Name) and n.id == "pyrt" and not isinstance(n.ctx, ast.Load))
        or (isinstance(n, ast.arg) and n.arg == "pyrt")
        or (isinstance(n, ast.ExceptHandler) and n.name == "pyrt")
        or (isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and n.name == "pyrt")
        or (isinstance(n, ast.alias) and (n.asname or n.name.split(".")[0]) == "pyrt")
        for n in nodes
    )
    displays = {t._binding for n in nodes if isinstance(n, ast.Assign) for t in n.targets
                if isinstance(n.value, ast.Dict) and hasattr(t, "_binding")}
    updated = {n.target for n in nodes if isinstance(n, ast.AugAssign)}
    for node in nodes:
        # `items.pop(i)` on a list raises IndexError when the list is empty or `i` is out
        # of range; like `int(text)`, it makes a function fallible only where a handler
        # may take the error
        if (facts is not None and isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "pop" and len(node.args) <= 1 and not node.keywords
                and not any(isinstance(arg, ast.Starred) for arg in node.args)
                and not getattr(node, "_api", "") and _truth_kind(node.func.value, facts) == "list"):
            node._api = "__py2v__.list_pop"
        # a missing key raises KeyError: "load", "once" (a call in the container) or "store"
        if (not isinstance(node, ast.Subscript) or isinstance(node.slice, (ast.Slice, ast.Tuple))
                or (isinstance(node.ctx, ast.Store) and node not in updated)
                or facts is None or _truth_kind(node.value, facts) != "dict"
                or runtime_name_shadowed
                or lenient and (getattr(node.value, "_binding", None) not in displays
                                or len(table.bindings[node.value._binding].sites) != 1)):
            continue
        if not any(isinstance(n, (ast.Call, ast.NamedExpr)) for n in ast.walk(node.value)):
            node._key_read = "load" if isinstance(node.ctx, ast.Load) else "store"
        elif isinstance(node.ctx, ast.Load):
            node._key_read = "once"
    candidates: Dict[int, ast.FunctionDef] = {}

    def candidate_for(stmt: ast.stmt, existing: Set[str]) -> Optional[int]:
        if not isinstance(stmt, ast.FunctionDef) or stmt.name == "main" or stmt.decorator_list:
            return None
        if stmt.args.vararg or stmt.args.kwarg or _is_generator(stmt):
            return None
        if stmt.returns is not None:
            declared = _unparse_expr(stmt.returns).replace("typing.", "")
            if declared.startswith("Optional[") or (
                    "|" in declared and "None" in [p.strip() for p in declared.split("|")]):
                # V has no result of an option (vk:no-result-of-option): such a function
                # keeps ending the program on an error until results carry a Maybe
                return None
        if _v_spelling(stmt.name) + "_py" in existing:
            return None
        binding_id = getattr(stmt, "_binding", None)
        if binding_id is None or table.bindings[binding_id].rebound:
            return None
        return binding_id

    existing_functions = {_v_spelling(s.name) for s in tree.body
                          if isinstance(s, ast.FunctionDef)}
    for stmt in tree.body:
        binding = candidate_for(stmt, existing_functions)
        if binding is not None and isinstance(stmt, ast.FunctionDef):
            candidates[binding] = stmt

    methods: Dict[Tuple[int, str], int] = {}
    receivers: Dict[int, int] = {}
    self_receivers: Dict[int, int] = {}
    if standalone:
        nodes = list(ast.walk(tree))
        written_attrs = {n.attr for n in nodes if isinstance(n, ast.Attribute) and
                         not isinstance(n.ctx, ast.Load)}
        if any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
               and n.func.id in ("setattr", "delattr") for n in nodes):
            written_attrs.update(n.attr for n in nodes if isinstance(n, ast.Attribute))
        subclassed = {base.id for child in nodes if isinstance(child, ast.ClassDef)
                      for base in child.bases if isinstance(base, ast.Name)}
        for cls in tree.body:
            if (not isinstance(cls, ast.ClassDef) or cls.bases or cls.keywords
                    or cls.decorator_list):
                continue
            owner = getattr(cls, "_binding", None)
            if owner is None or table.bindings[owner].rebound:
                continue
            functions = [n for n in cls.body if isinstance(n, ast.FunctionDef)]
            if any(n.name.startswith("__") and n.name != "__init__" for n in functions):
                continue
            names = {_v_spelling(n.name) for n in functions}
            for method in functions:
                if method.name.startswith("_") or method.name in written_attrs:
                    continue
                method_binding = candidate_for(method, names)
                if method_binding is not None:
                    methods[owner, method.name] = method_binding
                    # Self dispatch is exact only in a non-subclassed class.
                    if cls.name not in subclassed and method.args.args:
                        self_id = getattr(method.args.args[0], "_binding", None)
                        if self_id is not None and not table.bindings[self_id].rebound:
                            self_receivers[self_id] = owner
        for stmt in nodes:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                target, value = stmt.targets[0], stmt.value
            elif isinstance(stmt, ast.AnnAssign):
                target, value = stmt.target, stmt.value
            else:
                continue
            if isinstance(target, ast.Name) and isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
                receiver = getattr(target, "_binding", None)
                cls = getattr(value.func, "_binding", None)
                if (receiver is not None and cls is not None
                        and len(table.bindings[receiver].sites) == 1
                        and not table.bindings[receiver].rebound):
                    receivers[receiver] = cls
        direct_receivers = {id(n.func.value) for n in nodes if isinstance(n, ast.Call)
                            and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)}
        for node in nodes:
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and id(node) not in direct_receivers:
                receivers.pop(getattr(node, "_binding", None), None)
        exact = {(receivers.get(getattr(n.func.value, "_binding", None)), n.func.attr)
                 for n in nodes if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                 and isinstance(n.func.value, ast.Name)}
        definitions = {getattr(n, "_binding", None): n for n in nodes if isinstance(n, ast.FunctionDef)}
        active = {binding for method, binding in methods.items() if method in exact}
        # Include methods reached by a direct method through an exact self.
        pending = list(active)
        while pending:
            fn = definitions[pending.pop()]
            nodes_to_check = list(fn.body)
            while nodes_to_check:
                node = nodes_to_check.pop()
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef,
                                     ast.ClassDef, ast.Lambda, ast.DictComp,
                                     ast.ListComp, ast.SetComp, ast.GeneratorExp)):
                    continue
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and isinstance(node.func.value, ast.Name)):
                    owner = self_receivers.get(
                        getattr(node.func.value, "_binding", None))
                    target = methods.get((owner, node.func.attr))
                    if target is not None and target not in active:
                        active.add(target)
                        pending.append(target)
                nodes_to_check.extend(ast.iter_child_nodes(node))
        for binding in active:
            candidates[binding] = definitions[binding]

    def local_callee(call: ast.Call) -> Optional[int]:
        if isinstance(call.func, ast.Name):
            return getattr(call.func, "_binding", None)
        if isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name):
            receiver = getattr(call.func.value, "_binding", None)
            owner = receivers.get(receiver)
            if owner is None:
                owner = self_receivers.get(receiver)
            if owner is not None:
                return methods.get((owner, call.func.attr))
        return None

    closed = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef,
              ast.DictComp, ast.GeneratorExp)
    loops = (ast.For, ast.AsyncFor, ast.While)

    def plain_cleanup(stmts: List[ast.stmt]) -> bool:
        return all(isinstance(stmt, ast.Pass) or (
            isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call)
            and isinstance(stmt.value.func, ast.Name) and stmt.value.func.id == "print"
            and getattr(stmt.value.func, "_binding", None) is None
            and not stmt.value.keywords
            and all(isinstance(arg, ast.Constant) for arg in stmt.value.args))
            for stmt in stmts)

    def native_cleanup_allowed() -> bool:
        if not standalone:
            return False
        for item in ast.walk(tree):
            if isinstance(item, ast.Call):
                name = getattr(item, "_api", "")
                runtime = api.get(name) or api.get("__pyrt__." + name)
                if runtime and runtime.get("raises"):
                    return False
            if isinstance(item, ast.Raise):
                exc = item.exc
                if exc is None:
                    continue
                if (item.cause is not None or not isinstance(exc, ast.Call)
                        or not isinstance(exc.func, ast.Name)
                        or getattr(exc.func, "_binding", None) is not None
                        or exc.func.id not in ("Exception", "ValueError", "RuntimeError",
                                               "TypeError", "LookupError", "IndexError")
                        or exc.keywords or len(exc.args) > 1
                        or any(not isinstance(arg, ast.Constant) or not isinstance(arg.value, str)
                               for arg in exc.args)):
                    return False
        return True

    cleanup_supported = native_cleanup_allowed()

    def leaves_loop(stmts: List[ast.stmt]) -> bool:
        """Whether the statements hold a `break` or `continue` of an enclosing loop."""
        pending = list(stmts)
        while pending:
            node = pending.pop()
            if isinstance(node, (ast.Break, ast.Continue)):
                return True
            if isinstance(node, closed) or isinstance(node, loops):
                continue
            pending.extend(ast.iter_child_nodes(node))
        return False

    def lowerable(node: ast.AST) -> bool:
        return (isinstance(node, ast.Try) and bool(node.handlers)
                and (not node.finalbody or (cleanup_supported and plain_cleanup(node.finalbody)))
                and not leaves_loop(node.body))

    builtin_exceptions = _builtin_exception_names()
    local_classes = {c.name: [_unparse_expr(b) for b in c.bases]
                     for c in tree.body if isinstance(c, ast.ClassDef)}

    def exception_bases(name: str) -> Optional[List[str]]:
        """The bases of a class of this file down to the builtin ones, or None when the
        name is not an exception class this pass can vouch for."""
        if name in builtin_exceptions:
            return []
        if name not in local_classes:
            return None
        chain: List[str] = []
        pending = list(local_classes[name])
        seen = {name}
        while pending:
            base = pending.pop(0)
            if base in seen:
                continue
            seen.add(base)
            if base in builtin_exceptions:
                chain.append(base)
            elif base in local_classes:
                chain.append(base)
                pending.extend(local_classes[base])
            else:
                return None
        return chain if any(b in builtin_exceptions for b in chain) else None

    def raised_class(node: ast.Raise) -> str:
        """The class a `raise C(...)` or `raise C` names, when it is one this pass knows."""
        exc = node.exc
        if isinstance(exc, ast.Call) and not exc.keywords and not any(
                isinstance(a, ast.Starred) for a in exc.args):
            exc = exc.func
        if isinstance(exc, ast.Name) and exception_bases(exc.id) is not None:
            return exc.id
        return ""

    def calls_in(stmts: List[ast.stmt], into_try_bodies: bool) -> List[ast.AST]:
        """The calls and `raise` statements of straight-line code. A lowerable `try`
        contributes its handlers and `else` (they run as the function's own code); its
        body only when asked."""
        found: List[ast.AST] = []

        def walk(node: ast.AST) -> None:
            if isinstance(node, closed):
                return
            if isinstance(node, ast.Try) or type(node).__name__ == "TryStar":
                if not lowerable(node):
                    return
                if into_try_bodies:
                    for child in node.body:
                        walk(child)
                for handler in node.handlers:
                    for child in handler.body:
                        walk(child)
                for child in node.orelse:
                    walk(child)
                return
            if isinstance(node, (ast.Call, ast.Raise)) or hasattr(node, "_key_read"):
                found.append(node)
            for child in ast.iter_child_nodes(node):
                walk(child)

        for stmt in stmts:
            walk(stmt)
        return found

    def body_calls(node: ast.Try) -> List[ast.AST]:
        """The calls and raises of a try body that belong to this `try` (not to one nested
        in it)."""
        found: List[ast.AST] = []

        def walk(child: ast.AST) -> None:
            if isinstance(child, closed) or isinstance(child, ast.Try) \
                    or type(child).__name__ == "TryStar":
                return
            if isinstance(child, (ast.Call, ast.Raise)) or hasattr(child, "_key_read"):
                found.append(child)
            for inner in ast.iter_child_nodes(child):
                walk(inner)

        for stmt in node.body:
            walk(stmt)
        return found

    def handler_classes(handler: ast.ExceptHandler) -> Optional[List[str]]:
        """The class names a handler takes, as the runtime knows them; [] for a bare
        `except`; None when a class is not a plain name."""
        if handler.type is None:
            return []
        parts = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
        names: List[str] = []
        for part in parts:
            text = _unparse_expr(part)
            if not all(piece.isidentifier() for piece in text.split(".")):
                return None
            names.append("JSONDecodeError" if text == "json.JSONDecodeError" else text)
        return names

    if standalone:
        import builtins

        sites = list(ast.walk(tree))
        numeric_context = AnalysisContext(table=table, facts=facts)
        checked_prefix = "__py2v__.checked_"

        def static_handlers(node: ast.Try) -> bool:
            for handler in node.handlers:
                if handler.type is None:
                    continue
                types = handler.type.elts if isinstance(handler.type, ast.Tuple) else [handler.type]
                if not types or any(
                        not isinstance(part, ast.Name) or part.id not in builtin_exceptions
                        or getattr(part, "_binding", None) is not None for part in types):
                    return False
            return True

        native_operations = not any(
            isinstance(node, (ast.Raise, ast.ClassDef))
            or (isinstance(node, ast.Attribute) and node.attr == "__cause__")
            or (isinstance(node, ast.Try) and not static_handlers(node))
            or (isinstance(node, ast.Call)
                and (getattr(node, "_api", "") in _RUNTIME_ERROR_HELPERS
                     or (api.get(getattr(node, "_api", ""))
                         or api.get("__pyrt__." + getattr(node, "_api", "")) or {}).get("raises")))
            for node in sites)

        if native_operations:
            class CheckedOperations(ast.NodeTransformer):
                def __init__(self, caught: Set[str]) -> None:
                    self.caught = caught

                def visit(self, node: ast.AST) -> ast.AST:
                    if isinstance(node, closed + (ast.Try, ast.ListComp, ast.SetComp)):
                        return node
                    return super().visit(node)

                @staticmethod
                def make_call(node: ast.expr, operation: str, args: List[ast.expr],
                              annotation: str) -> ast.Call:
                    call = ast.copy_location(ast.Call(
                        func=ast.Name(id="py2v_checked_operation", ctx=ast.Load()),
                        args=args, keywords=[]), node)
                    call._api = checked_prefix + operation
                    call._runtime_annotation = annotation
                    return call

                def visit_BinOp(self, node: ast.BinOp) -> ast.expr:
                    if "ZeroDivisionError" not in self.caught or not isinstance(
                            node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
                        return self.generic_visit(node)
                    left = numeric_context.scalar_annotation(node.left)
                    right = numeric_context.scalar_annotation(node.right)
                    if left not in ("int", "float") or right not in ("int", "float"):
                        return self.generic_visit(node)
                    divisor = node.right.operand if isinstance(node.right, ast.UnaryOp) \
                        and isinstance(node.right.op, (ast.UAdd, ast.USub)) else node.right
                    if isinstance(divisor, ast.Constant) and divisor.value != 0:
                        return self.generic_visit(node)
                    floating = "float" in (left, right)
                    operation, message = {
                        ast.Div: ("true_div", "float division by zero" if floating else "division by zero"),
                        ast.FloorDiv: ("float_floor_div", "float floor division by zero") if floating
                        else ("floor_div", "integer division or modulo by zero"),
                        ast.Mod: ("float_mod", "float modulo by zero" if sys.version_info >= (3, 13)
                                  else "float modulo") if floating else ("mod", "integer modulo by zero"),
                    }[type(node.op)]
                    if sys.version_info >= (3, 15):
                        message = "division by zero"
                    self.generic_visit(node)
                    return self.make_call(node, operation,
                                          [node.left, node.right, ast.Constant(value=message)],
                                          "float" if floating or isinstance(node.op, ast.Div) else "int")

                def visit_Subscript(self, node: ast.Subscript) -> ast.expr:
                    if ("IndexError" not in self.caught or not isinstance(node.ctx, ast.Load)
                            or not isinstance(node.value, ast.List) or not node.value.elts
                            or numeric_context.scalar_annotation(node.slice) != "int"):
                        return self.generic_visit(node)
                    element_type = numeric_context.scalar_annotation(node)
                    if not element_type:
                        return self.generic_visit(node)
                    index = node.slice
                    if (isinstance(index, ast.Constant) and type(index.value) is int
                            and -len(node.value.elts) <= index.value < len(node.value.elts)):
                        return self.generic_visit(node)
                    self.generic_visit(node)
                    return self.make_call(node, "list_index", [node.value, node.slice], element_type)

            for node in sites:
                if not lowerable(node):
                    continue
                caught: Set[str] = set()
                for name in ("ZeroDivisionError", "IndexError"):
                    bases = {base.__name__ for base in getattr(builtins, name).__mro__}
                    for handler in node.handlers:
                        types = handler_classes(handler)
                        if types == [] or (types and bases.intersection(types)):
                            caught.add(name)
                if caught:
                    lower = CheckedOperations(caught)
                    node.body = [lower.visit(stmt) for stmt in node.body]

    def takes_every_exception(node: ast.Try) -> bool:
        for handler in node.handlers:
            classes = handler_classes(handler)
            if classes == [] or (classes and ("Exception" in classes or "BaseException" in classes)):
                return True
        return False

    # A KeyError handler may be waiting on its `try` body and on whatever that body names.
    named = {n.name: [n] for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    own = set(named)
    catching = [n for n in ast.walk(tree) if isinstance(n, ast.Try) and any(
        not names or {"KeyError", "LookupError", "Exception", "BaseException"} & {*names}
        for names in map(handler_classes, n.handlers))]
    # A caught KeyError carries Python tuple-valued args. Native PyError.args is
    # an array of Value, so its default V string form is not Python's tuple form.
    # Direct textual uses can be exact; other uses must not silently print Value(...).
    if any(hasattr(n, "_key_read") for n in nodes):
        for guarded_try in catching:
            for handler in guarded_try.handlers:
                classes = handler_classes(handler)
                if not handler.name or (classes and not (
                    {"KeyError", "LookupError", "Exception", "BaseException"} & set(classes)
                )):
                    continue
                attributes = {
                    n for statement in handler.body for n in ast.walk(statement)
                    if isinstance(n, ast.Attribute) and n.attr == "args"
                    and isinstance(n.value, ast.Name) and n.value.id == handler.name
                }
                for attr in attributes:
                    attr._api = "__py2v__.unsupported_keyerror_args"
                for statement in handler.body:
                    for call in ast.walk(statement):
                        if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                                and call.func.id in ("print", "str")):
                            for arg in call.args:
                                if arg in attributes:
                                    arg._api = "__py2v__.keyerror_args_text"

    pending = [stmt for node in catching for stmt in node.body]
    while pending:
        for node in ast.walk(pending.pop()):
            node._exposed = True
            pending += named.pop(getattr(node, "id", getattr(node, "attr", "")), [])

    def reorders(expr: ast.AST) -> bool:
        """Whether V could run a later `or` block before a call that already wraps one."""
        waits = {n for n in ast.walk(expr) for f in [getattr(n, "func", None)]
                 if getattr(f, "id", getattr(f, "attr", "")) in own
                 or {"_key_read", "_exposed"} <= vars(n).keys()}
        return any((n.lineno, n.col_offset) >= (c.end_lineno, c.end_col_offset)
                   for n in waits for c in waits if isinstance(c, ast.Call)
                   for a in c.args + c.keywords for m in ast.walk(a)
                   if isinstance(m, (ast.Call, ast.Subscript)))

    # Checked operations raise concrete V errors, which have no KeyError to hand on.
    routes = bool(catching) and not any(
        getattr(n, "_api", "").startswith("__py2v__.checked_") and "text" not in n._api
        or isinstance(n, (ast.BinOp, ast.Compare, ast.Call, ast.JoinedStr)) and reorders(n)
        for n in ast.walk(tree))

    def hides_a_name(node: ast.Try) -> bool:
        """Whether a guard's block would take the declaration of a name read outside it."""
        inside = {n for stmt in node.body for n in ast.walk(stmt)}
        names = {n for n in ast.walk(tree) if isinstance(n, ast.Name) and hasattr(n, "_binding")}
        old = {n._binding for n in names if n.lineno < node.lineno and isinstance(n.ctx, ast.Store)}
        taken = {n._binding for n in names & inside if isinstance(n.ctx, ast.Store)} - old
        return any(n._binding in taken for n in names - inside)

    fallible: Set[int] = set()

    def can_fail(call: ast.AST, may_reach_handler: bool = True) -> bool:
        if isinstance(call, ast.Subscript):
            return may_reach_handler and routes
        if isinstance(call, ast.Raise):
            # a bare `raise` is planned with the handler it stands in
            return call.exc is not None and raised_class(call) != ""
        api_name = getattr(call, "_api", "")
        if api_name in ("__py2v__.int_text", "__py2v__.list_pop"):
            return may_reach_handler
        if (api_name.startswith(("__py2v__.checked_", "__py2v__.native_value_error_",
                                 "__py2v__.native_index_error_"))
                or api_name in _RUNTIME_ERROR_HELPERS + _VALUE_ERROR_HELPERS
                + _STRING_VALUE_ERROR_HELPERS):
            return True
        entry = api.get(api_name) or api.get("__pyrt__." + api_name)
        if entry and entry.get("raises"):
            return True
        return local_callee(call) in fallible

    def tries_of(stmts: List[ast.stmt]) -> List[ast.Try]:
        found: List[ast.Try] = []
        pending = list(stmts)
        while pending:
            node = pending.pop()
            if isinstance(node, closed):
                continue
            if lowerable(node):
                found.append(node)
            pending.extend(ast.iter_child_nodes(node))
        return found

    def local_targets(calls: Iterable[ast.AST]) -> Set[int]:
        return {binding for call in calls if isinstance(call, ast.Call)
                and isinstance(call.func, ast.Name)
                and (binding := getattr(call.func, "_binding", None)) in candidates}

    # Decimal conversion can report an uncaught ValueError in plain V. A caller
    # that can catch it needs the same result/guard path as explicit-base parsing.
    scopes = [tree] + [n for n in ast.walk(tree)
                     if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    reaches_handler: Set[int] = set()
    pending_targets: Set[int] = set()
    for scope in scopes:
        for node in tries_of(scope.body):
            pending_targets.update(local_targets(body_calls(node)))
    while pending_targets:
        binding_id = pending_targets.pop()
        if binding_id in reaches_handler:
            continue
        reaches_handler.add(binding_id)
        pending_targets.update(local_targets(calls_in(candidates[binding_id].body, False))
                               - reaches_handler)

    def needs_result(binding_id: int, fn: ast.FunctionDef) -> bool:
        if any(can_fail(c, binding_id in reaches_handler) for c in calls_in(fn.body, False)):
            return True
        # a guarded failure that no handler of its `try` is sure to take leaves the function
        for t in tries_of(fn.body):
            if not (failing := [c for c in body_calls(t) if can_fail(c)]):
                continue
            if not takes_every_exception(t) and {*map(type, failing)} != {ast.Subscript}:
                return True
            if any(isinstance(c, ast.Raise) and c.exc is None
                   for h in t.handlers for c in calls_in(h.body, False)):
                return True
        return False

    while True:
        grown = {b for b, fn in candidates.items() if b not in fallible and needs_result(b, fn)}
        if not grown:
            break
        fallible |= grown

    scopes = [tree] + [n for n in ast.walk(tree)
                       if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    counter = 0
    for scope in scopes:
        own = scope.body
        for node in tries_of(own):
            guarded = [c for c in body_calls(node) if can_fail(c)]
            classes = [handler_classes(h) for h in node.handlers]
            if not guarded or any(c is None for c in classes):
                continue
            if all(isinstance(c, ast.Subscript) for c in guarded) and (
                    node not in catching or hides_a_name(node)):
                continue
            if getattr(node, "_guard", 0):
                continue  # reached again through an enclosing scope's walk
            counter += 1
            node._guard = counter
            for call in guarded:
                call._guard = counter
                if isinstance(call, ast.Raise):
                    call._mode = "guard"
                    call._bases = exception_bases(raised_class(call))
            for handler, names in zip(node.handlers, classes):
                handler._classes = names
                # a bare `raise` in the handler's own code passes the caught error on
                for inner in calls_in(handler.body, False):
                    if isinstance(inner, ast.Raise) and inner.exc is None:
                        inner._mode = "reraise"
                        inner._guard = counter
    for binding_id in fallible:
        fn = candidates[binding_id]
        fn._raises = True
        for call in calls_in(fn.body, False):
            if can_fail(call) and not getattr(call, "_guard", 0):
                if isinstance(call, ast.Raise):
                    call._mode = "result"
                    call._bases = exception_bases(raised_class(call))
                else:
                    call._propagate = True

    if standalone:
        explicit_main = next((s for s in tree.body if isinstance(s, ast.FunctionDef)
                              and s.name == "main"), None)
        constants = set(getattr(tree, "_module_consts", []))
        entry_stmts = []
        for stmt in tree.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                target = stmt.targets[0]
            elif isinstance(stmt, ast.AnnAssign):
                target = stmt.target
            else:
                target = None
            if not isinstance(target, ast.Name) or target.id not in constants:
                entry_stmts.append(stmt)
        entry = calls_in(entry_stmts, False)
        if explicit_main is not None:
            entry.extend(calls_in(explicit_main.body, False))
        passing = [c for c in entry if isinstance(c, ast.Call)
                   and can_fail(c) and not getattr(c, "_guard", 0)]
        if any(local_callee(c) in fallible for c in passing):
            for call in passing:
                call._propagate = True
        if _plan_native_exceptions(tree, table, entry, facts):
            for scope in scopes:
                for node in tries_of(scope.body):
                    if getattr(node, "_guard", 0) or not any(
                            can_fail(c) for c in calls_in(node.body, True)):
                        continue
                    counter += 1
                    node._guard = counter
                    for handler in node.handlers:
                        handler._classes = handler_classes(handler)


def _plan_native_exceptions(tree: ast.Module, table: symbols.SymbolTable,
                            entry: List[ast.AST], facts: Optional[Any]) -> bool:
    """Use concrete V errors in a file whose planned errors have known classes."""
    import builtins

    classes = {getattr(node, "_binding", None): node for node in tree.body
               if isinstance(node, ast.ClassDef)}
    if any(cls.name.startswith("Py2vError") for cls in classes.values()):
        return False
    api = _runtime_api()
    context = AnalysisContext(table=table, facts=facts)

    def hierarchy(expr: ast.AST, seen: Set[int]) -> Optional[List[str]]:
        if not isinstance(expr, ast.Name):
            return None
        binding = getattr(expr, "_binding", None)
        if binding is None:
            cls = getattr(builtins, expr.id, None)
            if not isinstance(cls, type) or not issubclass(cls, BaseException):
                return None
            if cls.__str__ is not BaseException.__str__ or issubclass(cls, SystemExit):
                return None
            return [base.__name__ for base in cls.__mro__ if issubclass(base, BaseException)]
        cls = classes.get(binding)
        if (cls is None or binding in seen or table.bindings[binding].rebound
                or cls.decorator_list or cls.keywords or len(cls.bases) != 1
                or any(not isinstance(stmt, ast.Pass) for stmt in cls.body)):
            return None
        bases = hierarchy(cls.bases[0], seen | {binding})
        return [expr.id, *bases] if bases else None

    entry_raises = {id(node) for node in entry if isinstance(node, ast.Raise)}
    entry_calls = {id(node) for node in entry if isinstance(node, ast.Call)}
    nodes = list(ast.walk(tree))
    args_reads = {id(node) for node in nodes if isinstance(node, ast.Attribute) and node.attr == "args"}
    displays = {id(arg) for node in nodes if isinstance(node, ast.Call)
                     and isinstance(node.func, ast.Name) and node.func.id in ("print", "str")
                     and getattr(node.func, "_binding", None) is None for arg in node.args}
    handlers = {getattr(node, "_binding", None) for node in nodes
                if isinstance(node, ast.ExceptHandler) and node.name is not None}
    handlers.discard(None)

    def caught_name(expr: ast.AST) -> bool:
        if not isinstance(expr, ast.Name):
            return False
        binding = getattr(expr, "_binding", None)
        return binding in handlers and not table.bindings[binding].rebound

    if not args_reads <= displays or any(
            isinstance(node, ast.Attribute) and node.attr == "__cause__"
            and (id(node) not in displays or not caught_name(node.value)) for node in nodes):
        return False
    planned: List[Tuple[ast.Raise, str, List[str]]] = []
    helpers: List[Tuple[ast.Call, str]] = []
    annotations: List[Tuple[ast.expr, str]] = []
    for node in nodes:
        if hasattr(node, "_key_read") and {"_guard", "_propagate"} & vars(node).keys():
            return False  # a routed missing key is the runtime's KeyError
        if isinstance(node, ast.Call):
            name = getattr(node, "_api", "")
            runtime = api.get(name) or api.get("__pyrt__." + name)
            if name in _RUNTIME_ERROR_HELPERS or (runtime and runtime.get("raises")):
                return False
            if name in _VALUE_ERROR_HELPERS:
                if not (getattr(node, "_guard", 0) or getattr(node, "_propagate", False)
                        or id(node) in entry_calls):
                    return False
                helpers.append((node, "value_error_" + name.split(".", 1)[1]))
            if name in _STRING_VALUE_ERROR_HELPERS and (getattr(node, "_guard", 0)
                                                        or getattr(node, "_propagate", False)):
                helpers.append((node, "value_error_" + name.split(".", 1)[1]))
            if name == "__py2v__.list_pop" and (getattr(node, "_guard", 0)
                                                or getattr(node, "_propagate", False)):
                helpers.append((node, "index_error_list_pop"))
        if isinstance(node, ast.Try):
            for handler in node.handlers:
                expr = handler.type
                if expr is None:
                    continue
                types = expr.elts if isinstance(expr, ast.Tuple) else [expr]
                if not types or any(hierarchy(item, set()) is None for item in types):
                    return False
        if not isinstance(node, ast.Raise):
            continue
        mode = getattr(node, "_mode", "")
        if mode == "reraise":
            continue
        if mode not in ("guard", "result") and id(node) not in entry_raises:
            return False
        if node.cause is not None and not caught_name(node.cause) and not (
                isinstance(node.cause, ast.Constant) and node.cause.value is None):
            return False
        expr = node.exc
        if isinstance(expr, ast.Call):
            if expr.keywords:
                return False
            for arg in expr.args:
                kind = context.scalar_annotation(arg)
                if isinstance(arg, ast.Constant):
                    kind = {str: "string", bool: "bool", int: "int"}.get(type(arg.value), "")
                    if kind == "int" and not -(1 << 63) <= arg.value < 1 << 63:
                        return False
                elif isinstance(arg, ast.JoinedStr):
                    kind = "string"
                if kind not in ("string", "int", "bool"):
                    return False
                if kind == "string" and (args_reads or len(expr.args) > 1) and (
                        not isinstance(arg, ast.Constant) or
                        not all(c.isprintable() or c in "\n\r\t" for c in arg.value)):
                    return False
                annotations.append((arg, kind))
            expr = expr.func
        bases = hierarchy(expr, set()) if expr is not None else None
        if (bases is None or "Exception" not in bases or not isinstance(expr, ast.Name)
                or expr.id != bases[0] or not expr.id.isascii() or not expr.id.isalnum()):
            return False
        planned.append((node, "native_guard" if mode == "guard" else "native_result", bases[1:]))

    for node, mode, bases in planned:
        node._mode = mode
        node._bases = bases
    for arg, kind in annotations:
        arg._runtime_annotation = kind
    for call, helper in helpers:
        call._api = "__py2v__.native_" + helper
    return bool(planned or helpers)


@functools.lru_cache(maxsize=None)
def _builtin_method_names() -> frozenset:
    """The public methods of the builtin types a value of unknown type can be."""
    return frozenset(name for kind in (str, list, dict, set, tuple, bytes)
                     for name in dir(kind) if not name.startswith("_"))


def _builtin_exception_names() -> frozenset:
    """The builtin exception classes, as Python itself lists them."""
    import builtins
    return frozenset(name for name, value in vars(builtins).items()
                     if isinstance(value, type) and issubclass(value, BaseException))


def _mark_module_constants(tree: ast.Module, table: Optional[symbols.SymbolTable],
                           package: bool, facts: Optional[Any] = None) -> None:
    """Name the module-level values that functions read, so they become V constants.

    A V function cannot see a local of `main`. A name bound once at module level to a
    literal value, and read inside a function, is declared as a module constant instead;
    in a single file, so is a value computed from constants (`_computed_constant`), and a
    name another constant's value reads. A name that another scope also binds stays where
    it was: V refuses a local that repeats a constant's name.
    """
    if table is None:
        return
    read_in_function: set = set()
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            read_in_function |= _names_read(fn)
    read_in_initializer: set = set()
    if package:
        # Package initializers also become V module declarations. Preserve
        # annotated constants used by another initializer, even if no function
        # reads the name directly.
        for stmt in tree.body:
            if isinstance(stmt, (ast.Assign, ast.AnnAssign)) and stmt.value is not None:
                read_in_initializer |= _names_read(stmt.value)
    else:
        # A constant is initialized before `main`, so a name its value reads has to be a
        # constant too: `colors = (red, white, blue)` needs `red` when a function reads `colors`.
        values = {getattr(stmt.targets[0], "_binding", None): stmt.value for stmt in tree.body
                  if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1}
        values.update((getattr(stmt.target, "_binding", None), stmt.value) for stmt in tree.body
                      if isinstance(stmt, ast.AnnAssign) and stmt.value is not None)
        pending = [binding_id for binding_id in read_in_function if binding_id in values]
        while pending:
            for binding_id in _names_read(values[pending.pop()]) - read_in_initializer:
                if binding_id in values:
                    read_in_initializer.add(binding_id)
                    pending.append(binding_id)
    spellings: Dict[str, int] = {}
    for b in table.bindings:
        key = _v_spelling(b.name)
        spellings[key] = spellings.get(key, 0) + 1
    # `literal` holds the literal values a function reads, built from such values only;
    # any other constant has to pass `_computed_constant`
    constants: set = set()
    literal: set = set()
    unplain: set = set()
    picked: List[Tuple[Optional[int], str, Optional[ast.expr]]] = []
    escaping: List[set] = []
    for index, stmt in enumerate(tree.body):
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            target, value = stmt.targets[0], stmt.value
        elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
            target, value = stmt.target, stmt.value
        else:
            continue
        if not isinstance(target, ast.Name):
            continue
        if getattr(stmt, "_module_branch_choice", False):
            picked.append((None, target.id, None))
            continue
        binding_id = getattr(target, "_binding", None)
        needed_by_initializer = binding_id in read_in_initializer and (
            not package or isinstance(stmt, ast.AnnAssign))
        if binding_id is None or (binding_id not in read_in_function and not needed_by_initializer):
            continue
        b = table.bindings[binding_id]
        if b.scope != 0 or b.rebound or b.declared_global or spellings.get(_v_spelling(b.name), 0) != 1:
            continue
        if (package or binding_id in read_in_function) and _constant_display(value, literal):
            literal.add(binding_id)
        elif package or not _computed_constant(tree, index, binding_id, constants, facts,
                                               escaping, unplain):
            continue
        constants.add(binding_id)
        if not package and not _plain_text(value, unplain):
            unplain.add(binding_id)
        picked.append((binding_id, target.id, value))
    if not package:
        # A name picked only for another initializer stays a local when that one is not picked.
        read = set(read_in_function)
        for index in range(len(picked) - 1, -1, -1):
            binding_id, _, value = picked[index]
            if value is not None and binding_id not in read:
                del picked[index]
            elif value is not None:
                read |= _names_read(value)
    tree._module_consts = [name for _, name, _ in picked]


def _refuse_hidden_module_reads(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Stop at a function's read of a module variable that is not a V constant where the
    function binds a name of the same V spelling (`N` and a parameter `n`): the variable
    stays a local of `main`, and V would read the function's own name in its place."""
    if table is None:
        return
    constants = set(getattr(tree, "_module_consts", []))
    # A single immutable literal assigned before the function is safe to inline,
    # avoiding both the V spelling collision and a false refusal.
    literals = {}
    for stmt in tree.body:
        if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                and isinstance(stmt.targets[0], ast.Name)
                and isinstance(stmt.value, ast.Constant)
                and type(stmt.value.value) in (int, float, str, bool, type(None))):
            bid = getattr(stmt.targets[0], "_binding", None)
            if (bid is not None and not table.bindings[bid].rebound
                    and (type(stmt.value.value) is not int
                         or -(2 ** 63) <= stmt.value.value < 2 ** 63)):
                literals[bid] = (stmt.value.value, stmt.lineno)

    def outermost(sid: Optional[int]) -> Optional[int]:
        found = None
        while sid is not None and table.scopes[sid].kind != "module":
            if table.scopes[sid].kind in ("function", "lambda"):
                found = sid
            sid = table.scopes[sid].parent
        return found

    spelled: Dict[int, set] = {}
    for b in table.bindings:
        top = outermost(b.scope)
        if top is not None:
            spelled.setdefault(top, set()).add(_v_spelling(b.name))

    class Refuse(ast.NodeTransformer):
        def __init__(self, names: set, function_line: int) -> None:
            self.names = names
            self.function_line = function_line

        def visit_Name(self, node: ast.Name) -> ast.expr:
            bid = getattr(node, "_binding", None)
            b = table.bindings[bid] if bid is not None else None
            if (b is None or not isinstance(node.ctx, ast.Load) or b.scope != 0
                    or b.declared_global or b.name in constants
                    or any(how in ("def", "class", "import") for _, _, how in b.sites)
                    or _v_spelling(b.name) not in self.names):
                return node
            literal = literals.get(bid)
            if literal is not None and literal[1] < self.function_line:
                return ast.copy_location(ast.Constant(value=literal[0]), node)
            call = ast.Call(func=ast.Name(id="py2v_unsupported_hidden_module_name", ctx=ast.Load()),
                            args=[ast.Constant(value=node.id)], keywords=[])
            return ast.copy_location(call, node)

    for fn in list(ast.walk(tree)):
        sid = getattr(fn, "_scope_id", None)
        if (isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
                and sid is not None and outermost(sid) == sid and spelled.get(sid)):
            refuse = Refuse(spelled[sid], fn.lineno)
            if isinstance(fn, ast.Lambda):
                fn.body = refuse.visit(fn.body)
            else:
                fn.body = [refuse.visit(stmt) for stmt in fn.body]


def _names_read(node: ast.AST) -> set:
    """The bindings of the names an expression or definition reads."""
    return {getattr(name, "_binding", None) for name in ast.walk(node)
            if isinstance(name, ast.Name) and isinstance(name.ctx, ast.Load)}


# Methods that change a list, dict or set in place.
_CONTAINER_MUTATORS = frozenset((
    "add", "append", "clear", "difference_update", "discard", "extend", "insert",
    "intersection_update", "pop", "popitem", "remove", "reverse", "setdefault", "sort",
    "symmetric_difference_update", "update"))


def _computed_constant(tree: ast.Module, index: int, binding_id: int, constants: set,
                       facts: Optional[Any], escaping: List[set], unplain: set) -> bool:
    """Whether the module value bound by `tree.body[index]`, computed from constants, can be
    a V constant, which is computed before `main`: nothing written above it may print, as
    computing it could stop the program on an integer overflow."""
    value, initialized = tree.body[index].value, set()
    return (all(_silent_statement(stmt, facts, initialized) for stmt in tree.body[:index])
            and _raise_free(value, constants & initialized, facts) and _future_statements_first(tree)
            and _plain_constant(tree, binding_id, value, facts, escaping, unplain))


def _raise_free(value: ast.AST, constants: set, facts: Optional[Any]) -> bool:
    """A value built from literals and `constants` whose runtime calls are pure and whose
    operations and builtin calls raise nothing (`_constant_display` with a scope), so
    computing it earlier or later than Python cannot be seen."""
    return _constant_display(value, constants, frozenset(), facts)


def _future_statements_first(tree: ast.Module) -> bool:
    """Every future statement comes first in the file, after its docstring: `ast.parse`
    accepts one anywhere, but CPython refuses to compile such a file."""
    def future(node: ast.AST) -> bool:
        return isinstance(node, ast.ImportFrom) and node.module == "__future__" and not node.level
    body = tree.body[1:] if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(
        tree.body[0].value, ast.Constant) and isinstance(tree.body[0].value.value, str) else tree.body
    leading = next((i for i, stmt in enumerate(body) if not future(stmt)), len(body))
    return sum(map(future, ast.walk(tree))) == leading


def _pure_api(node: ast.AST) -> bool:
    """A runtime call that only computes a value: one of py2v's own helpers, or a set made
    from given elements. Other runtime functions may print, call back or keep state."""
    if not isinstance(node, ast.Call):
        return True
    api = getattr(node, "_api", "")
    return api.startswith("__py2v__.") or api in ("__pyrt__.frozenset_from", "__pyrt__.new_set")


def _plain_constant(tree: ast.Module, binding_id: int, value: ast.expr, facts: Optional[Any],
                    escaping: List[set], unplain: set) -> bool:
    """Whether every reader sees the same value in a V constant: a flat value, and for a
    container, one with plain text that the program never changes or hands where it could
    change."""
    kind = _flat_kind(value, facts)
    if kind not in ("list", "dict"):
        return bool(kind)
    if not escaping:
        escaping.append(_escaping_bindings(tree))
    return binding_id not in escaping[0] and _plain_text(value, unplain)


def _plain_text(node: ast.AST, unplain: set) -> bool:
    """Whether the strings of a value print alike in V and Python inside a list or dict: each
    comes from a literal or a call that keeps text plain (`_plain_string`, `_plain_call`), or
    from a constant not in `unplain`."""
    for part in ast.walk(node):
        if isinstance(part, ast.Name):
            plain = getattr(part, "_binding", None) not in unplain
        elif isinstance(part, ast.Call):
            plain = _plain_call(part)
        else:
            plain = not isinstance(part, ast.Constant) or not isinstance(
                part.value, str) or _plain_string(part.value)
        if not plain:
            return False
    return True


def _plain_call(call: ast.Call) -> bool:
    """A builtin call whose text, if any, is its arguments' or a plain character, or the
    source of a comprehension: no runtime call."""
    func = call.func
    if not getattr(call, "_api", "") and getattr(func, "_binding", None) is None and (
            isinstance(func, ast.Name) and func.id == "range"
            or _iterated_value(call)[0] is not call):
        # numbers, a dict's entries or a string's characters
        return True
    if getattr(call, "_api", "") or not isinstance(func, ast.Name) or (
            func.id not in _CONSTANT_BUILTINS or getattr(func, "_binding", None) is not None):
        return False
    if func.id == "chr":
        code = _literal_number(call.args[0]) if len(call.args) == 1 else None
        return isinstance(code, int) and 0 <= code < 0x110000 and _plain_string(chr(code))
    return True


def _plain_string(text: str) -> bool:
    """Text that V prints inside a list or dict as Python does."""
    return "'" not in text and "\\" not in text and text.isprintable()


def _escaping_bindings(tree: ast.Module) -> set:
    """The bindings whose value the program changes in place, or hands to code that could
    change or keep it: in V an alias of a constant is a copy."""
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    found = set()
    for name in ast.walk(tree):
        if not isinstance(name, ast.Name) or not isinstance(name.ctx, ast.Load):
            continue
        node, up = name, parents.get(name)
        while isinstance(up, (ast.Subscript, ast.Attribute)) and up.value is node:
            # `x[i] = v`, `del x[i]`, `x.append(v)`, `x[i].sort()`
            if not isinstance(up.ctx, ast.Load) or isinstance(up, ast.Attribute) and (
                    up.attr in _CONTAINER_MUTATORS):
                found.add(getattr(name, "_binding", None))
            node, up = up, parents.get(up)
        if node is not name:
            continue
        # the value itself, also through `y or x`, `x if c else y` and `f(key=x)`
        while isinstance(up, (ast.BoolOp, ast.IfExp, ast.keyword)) and getattr(
                up, "test", None) is not node:
            node, up = up, parents.get(up)
        if isinstance(up, (ast.Assign, ast.AnnAssign, ast.NamedExpr, ast.Return, ast.Yield,
                           ast.YieldFrom, ast.Lambda, ast.arguments, ast.List, ast.Tuple,
                           ast.Set, ast.Dict, ast.ListComp, ast.SetComp, ast.DictComp,
                           ast.GeneratorExp)) or (
                isinstance(up, ast.Call) and node is not up.func and not _reading_call(up)):
            found.add(getattr(name, "_binding", None))
    return found


def _reading_call(call: ast.Call) -> bool:
    """A call that only reads its arguments: a builtin, or a method of a string literal."""
    func = call.func
    return (isinstance(func, ast.Name) and getattr(func, "_binding", None) is None
            or isinstance(func, ast.Attribute) and isinstance(func.value, ast.Constant))


def _silent_statement(stmt: ast.stmt, facts: Optional[Any], initialized: set) -> bool:
    """A module statement proved to make no visible effects before a hoisted constant:
    no imports but future statements, decorators, custom class bases or nonliteral function
    defaults. An assignment defines a lambda without defaults or has a value that cannot raise
    (`_raise_free`) and reads only names bound above it (`initialized`, which it extends):
    Python stops on `[1][5]`, `chr(-1)` or a name read before its binding above the
    constant, and the V emitted for them does not."""
    if isinstance(stmt, ast.Pass):
        return True
    # A future statement only selects how the file is compiled: a known feature runs nothing.
    if isinstance(stmt, ast.ImportFrom) and stmt.module == "__future__" and not stmt.level:
        return all(a.name in __future__.all_feature_names for a in stmt.names)
    # Imports can print, fail, execute module code or change globals before a constant.
    if isinstance(stmt, (ast.Import, ast.ImportFrom)):
        return False
    if isinstance(stmt, ast.Expr):
        return isinstance(stmt.value, ast.Constant)
    if isinstance(stmt, (ast.Assign, ast.AnnAssign)):
        targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
        value = stmt.value
        silent = all(isinstance(t, ast.Name) for t in targets) and (
            value is None or _raise_free(value, initialized, facts) or isinstance(value, ast.Lambda)
            and not value.args.defaults and not any(value.args.kw_defaults))
        if value is not None:
            initialized.update(getattr(t, "_binding", None) for t in targets)
        return silent
    if not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) or getattr(
            stmt, "_main_guard", False):
        return False
    # Even a builtin or imported decorator can print, raise or mutate module state.
    if stmt.decorator_list:
        return False
    if isinstance(stmt, ast.ClassDef):
        # Bases can execute metaclasses and __init_subclass__ even with a quiet body, which
        # runs now and may read the module names bound so far and its own.
        scope = set(initialized)
        silent = not stmt.bases and not stmt.keywords and all(
            _silent_statement(s, facts, scope) for s in stmt.body)
    else:
        # Nonliteral defaults can call functions or raise when the definition is executed.
        silent = all(isinstance(d, ast.Constant)
                     for d in stmt.args.defaults + stmt.args.kw_defaults if d is not None)
    initialized.add(getattr(stmt, "_binding", None))
    return silent


def _is_display(node: ast.AST) -> bool:
    """A dict or list written out, with no `**` or `*` part."""
    if isinstance(node, ast.Dict):
        return all(k is not None for k in node.keys)
    return (isinstance(node, ast.List) and isinstance(node.ctx, ast.Load)
            and not any(isinstance(e, ast.Starred) for e in node.elts))


def _deep_box(node: ast.expr) -> ast.expr:
    """The runtime value of an expression. A display inside a boxed display is boxed at
    every level: the runtime value of a dict holds runtime values, not V maps."""
    if getattr(node, "_dynamic", False):
        return node
    if isinstance(node, ast.Constant) and isinstance(node.value, float):
        number = _runtime_call("to_float", [_runtime_call("box", [node], node)], node)
        return _runtime_call("box", [number], node)
    if (isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd))
            and isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, float)):
        number = _runtime_call("to_float", [_runtime_call("box", [node.operand], node)], node)
        signed = ast.copy_location(ast.UnaryOp(op=node.op, operand=number), node)
        return _runtime_call("box", [signed], node)
    if _is_display(node):
        if isinstance(node, ast.Dict):
            node.values = [_deep_box(v) for v in node.values]
        else:
            node.elts = [_deep_box(e) for e in node.elts]  # type: ignore[attr-defined]
    return _runtime_call("box", [node], node)


def _box_mixed_displays(tree: ast.Module, table: Optional[symbols.SymbolTable],
                        facts: Optional[infer.TypeFacts]) -> None:
    """A list or dict display whose values are not all of one type holds runtime values:
    `["a", 1.5, 2]` becomes a list of `pyrt.box(...)` of each, as a V array has one element
    type (vk:mixed-array-needs-a-sum-type). A display of one type is left as written."""
    if table is None or facts is None or any(b.name == "pyrt" for b in table.bindings):
        return

    def kind(node: ast.expr) -> str:
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        if type_id is None:
            return "?"
        entry = facts.types[type_id]
        # The kind alone: two lists count as one type here, whatever their elements (an
        # empty list beside a list of ints, or lists of mixed numbers, are left to V).
        return entry["k"] if entry["k"] not in ("unknown", "dynamic", "union") else "?"

    def mixed(values: List[ast.expr]) -> bool:
        if len(values) < 2 or any(isinstance(v, ast.Starred) or v is None for v in values):
            return False
        kinds = {kind(v) for v in values}
        if any(getattr(v, "_dynamic", False) for v in values) and not all(
                getattr(v, "_dynamic", False) for v in values):
            # a runtime value beside values of a known plain type or displays: all of
            # them are runtime values in the display
            return all(getattr(v, "_dynamic", False) or _is_display(v)
                       or kind(v) in ("int", "float", "str", "bool", "none") for v in values)
        if "?" in kinds:
            return False
        if kinds <= {"int", "float"} or kinds <= {"int", "bool"}:
            return False  # the backend has its own handling of mixed numbers
        return len(kinds) > 1

    display, deep = _is_display, _deep_box

    for node in ast.walk(tree):
        if isinstance(node, ast.List) and isinstance(node.ctx, ast.Load) and mixed(node.elts):
            node.elts = [deep(e) for e in node.elts]
        elif isinstance(node, ast.Dict) and all(k is not None for k in node.keys):
            if mixed(node.values):
                node.values = [deep(v) for v in node.values]
            elif (len({kind(v) for v in node.values}) > 1
                  and any(display(v) for v in node.values)):
                # Values of unknown type beside a nested display: the dict holds runtime
                # values, which V makes of a plain value by itself but not of a map or array.
                node.values = [deep(v) if display(v) else v for v in node.values]


_RUNTIME_API: Optional[Dict[str, Dict[str, Any]]] = None
# Modules whose calls are resolved here. The others in the manifest (json, pathlib, os,
# sys, time, re) still have their own lowering in the backend.
_RUNTIME_API_MODULES = ("datetime", "sqlite3", "pathlib", "logging", "argparse", "subprocess",
                        "hashlib", "uuid", "shutil", "tempfile", "base64", "secrets", "json", "re", "time",
                        "mcp")
# The classes of those modules that have a V type (runtime_class_types in the backend).
_RUNTIME_API_CLASS_SET: Optional[frozenset] = None


def _runtime_classes() -> frozenset:
    """The classes of the enabled runtime modules, by Python name: every manifest entry
    that states a V type, and every class named as the receiver of a method or property."""
    global _RUNTIME_API_CLASS_SET
    if _RUNTIME_API_CLASS_SET is None:
        found = set()
        for name, entry in _runtime_api().items():
            # (what `Path.stat()` gives is declared as the `os` module's class)
            if name.split(".")[0] not in _RUNTIME_API_MODULES and not name.startswith("os.stat_result"):
                continue
            if entry.get("v_type") and entry.get("kind") in ("class", "constructor"):
                found.add(name)
            receiver = entry.get("receiver")
            if receiver and entry.get("kind") in ("method", "property"):
                found.add(receiver)
        _RUNTIME_API_CLASS_SET = frozenset(found)
    return _RUNTIME_API_CLASS_SET


def _runtime_api() -> Dict[str, Dict[str, Any]]:
    """The runtime library's manifest (pyrt/api.json beside the frontend), by Python name."""
    global _RUNTIME_API
    if _RUNTIME_API is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pyrt", "api.json")
        try:
            with open(path, "r", encoding="utf-8") as handle:
                _RUNTIME_API = {e["python"]: e for e in json.load(handle)}
        except (OSError, ValueError):
            _RUNTIME_API = {}
    return _RUNTIME_API


def _annotate_namespace_parameters(tree: ast.Module, table: symbols.SymbolTable) -> bool:
    """A parameter with no annotation that is only read as a parsed command line is
    annotated as one (`def cmd_list(args): ... args.limit`). The evidence: the file adds
    arguments to a parser, the parameter is never assigned, called on, indexed or
    iterated, at least one attribute of it is read, and every attribute read is the name
    of an argument the file adds (or `func`, `command`, the names subcommands set).
    Returns whether any parameter was annotated."""
    names: Set[str] = set()
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in ("add_argument", "add_subparsers", "set_defaults")):
            continue
        if node.func.attr != "add_argument":
            names.update(k.arg for k in node.keywords if k.arg is not None)
            names.update(k.value.value for k in node.keywords
                         if k.arg == "dest" and isinstance(k.value, ast.Constant)
                         and isinstance(k.value.value, str))
            continue
        flags = [a.value for a in node.args
                 if isinstance(a, ast.Constant) and isinstance(a.value, str)]
        if not flags or len(flags) != len(node.args):
            continue
        dest = next((k.value.value for k in node.keywords if k.arg == "dest"
                     and isinstance(k.value, ast.Constant) and isinstance(k.value.value, str)), None)
        longs = [f for f in flags if f.startswith("--")]
        names.add(dest or (longs[0][2:] if longs else flags[0].lstrip("-")).replace("-", "_"))
    if not names:
        return False
    found = False
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        params = {getattr(a, "_binding", None): a for a in fn.args.posonlyargs + fn.args.args
                  if a.arg not in ("self", "cls") and a.annotation is None}
        params.pop(None, None)
        if not params:
            continue
        read: Dict[int, Set[str]] = {b: set() for b in params}
        bases = set()
        for node in ast.walk(fn):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) \
                    and isinstance(node.ctx, ast.Load):
                binding_id = getattr(node.value, "_binding", None)
                if binding_id in read:
                    read[binding_id].add(node.attr)
                    bases.add(id(node.value))
        other: Set[int] = set()
        for node in ast.walk(fn):
            if isinstance(node, ast.Name) and id(node) not in bases \
                    and getattr(node, "_binding", None) in read:
                other.add(node._binding)  # used whole, stored to, indexed or iterated
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                    and id(node.func.value) in bases and node.func.attr not in ("func",):
                other.add(getattr(node.func.value, "_binding", None))  # a method called on it
        for binding_id, attrs in read.items():
            if (not attrs or binding_id in other or table.bindings[binding_id].rebound
                    or not attrs <= names):
                continue
            arg = params[binding_id]
            arg.annotation = ast.copy_location(ast.Name(id="Namespace", ctx=ast.Load()), arg)
            arg.annotation._api = "argparse.Namespace"
            found = True
    return found


def _annotate_database_parameters(tree: ast.Module, table: symbols.SymbolTable,
                                  api: Dict[str, Dict[str, Any]]) -> bool:
    """A parameter with no annotation (or annotated `Any` or `object`) that is only used as
    a database connection, or only as a cursor, is annotated as one. The evidence is the methods called on it: every one must be
    a method of the class, and at least one must belong to that class alone (`commit`,
    `cursor`, `rollback`, `executescript` for a connection; `fetchone`, `fetchall`,
    `fetchmany` for a cursor). A parameter on which only `execute` is called is a connection
    when the result of the call is fetched from or iterated, which a cursor's own `execute`
    result also allows, so there the parameter's name decides (`conn`, `db`; `cur`).
    Returns whether any parameter was annotated."""
    methods = {cls: {name.rsplit(".", 1)[1] for name, e in api.items()
                     if name.startswith(cls + ".") and e.get("kind") == "method"}
               for cls in ("sqlite3.Connection", "sqlite3.Cursor")}
    if not all(methods.values()):
        return False
    own = {"sqlite3.Connection": methods["sqlite3.Connection"] - methods["sqlite3.Cursor"],
           "sqlite3.Cursor": methods["sqlite3.Cursor"] - methods["sqlite3.Connection"]}
    found = False
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        params = {getattr(a, "_binding", None): a
                  for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs
                  if a.arg not in ("self", "cls") and (
                      a.annotation is None
                      # `Any` and `object` say nothing about the value either
                      or _unparse_expr(a.annotation) in ("Any", "object", "typing.Any"))}
        params.pop(None, None)
        if not params:
            continue
        called: Dict[int, Set[str]] = {b: set() for b in params}
        other: Set[int] = set()
        callees = set()
        for node in ast.walk(fn):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)):
                binding_id = getattr(node.func.value, "_binding", None)
                if binding_id in called:
                    called[binding_id].add(node.func.attr)
                    callees.add(id(node.func.value))
        for node in ast.walk(fn):
            if isinstance(node, ast.Name) and id(node) not in callees:
                binding_id = getattr(node, "_binding", None)
                if binding_id in called and isinstance(node.ctx, ast.Store):
                    other.add(binding_id)  # rebound: not one object
        for binding_id, names in called.items():
            if not names or binding_id in other or table.bindings[binding_id].rebound:
                continue
            fits = [cls for cls in methods if names <= methods[cls]]
            chosen = ""
            if len(fits) == 1:
                chosen = fits[0]
            elif len(fits) == 2:
                proven = [cls for cls in fits if names & own[cls]]
                word = params[binding_id].arg.lower()
                if len(proven) == 1:
                    chosen = proven[0]
                elif "conn" in word or word in ("db", "database"):
                    chosen = "sqlite3.Connection"
                elif word.startswith("cur"):
                    chosen = "sqlite3.Cursor"
            if chosen:
                arg = params[binding_id]
                arg.annotation = ast.Name(id=chosen.rsplit(".", 1)[1], ctx=ast.Load())
                ast.copy_location(arg.annotation, arg)
                arg.annotation._api = chosen
                found = True
    return found


def _annotate_subparser_parameters(tree: ast.Module, table: symbols.SymbolTable,
                                   api: "dict[str, dict[str, Any]]") -> bool:
    """Recognize an untyped parameter used only to add argparse subparsers."""
    cls = "argparse._SubParsersAction"
    if cls + ".add_parser" not in api:
        return False

    # Calling a method named add_parser does not establish an argparse receiver.
    # Only specialize helpers whose visible callers pass an actual subparser action.
    argparse_modules: Set[int] = set()
    parser_factories: Set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                binding_id = getattr(alias, "_binding", None)
                if alias.name == "argparse" and binding_id is not None:
                    if not table.bindings[binding_id].rebound:
                        argparse_modules.add(binding_id)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == "argparse":
            for alias in node.names:
                binding_id = getattr(alias, "_binding", None)
                if alias.name == "ArgumentParser" and binding_id is not None:
                    if not table.bindings[binding_id].rebound:
                        parser_factories.add(binding_id)

    def constructs_parser(value: ast.AST) -> bool:
        if not isinstance(value, ast.Call):
            return False
        func = value.func
        if isinstance(func, ast.Name):
            return getattr(func, "_binding", None) in parser_factories
        return (isinstance(func, ast.Attribute) and func.attr == "ArgumentParser"
                and isinstance(func.value, ast.Name)
                and getattr(func.value, "_binding", None) in argparse_modules)

    def constructs_action(value: ast.AST, parsers: Set[int]) -> bool:
        if not isinstance(value, ast.Call) or not isinstance(value.func, ast.Attribute):
            return False
        if value.func.attr != "add_subparsers":
            return False
        receiver = value.func.value
        return (isinstance(receiver, ast.Name)
                and getattr(receiver, "_binding", None) in parsers) or constructs_parser(receiver)

    assignments = [stmt for stmt in ast.walk(tree)
                   if isinstance(stmt, (ast.Assign, ast.AnnAssign))]
    parsers: Set[int] = set()
    for stmt in assignments:
        if not constructs_parser(stmt.value):
            continue
        targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
        for target in targets:
            if isinstance(target, ast.Name):
                binding_id = getattr(target, "_binding", None)
                if binding_id is not None and not table.bindings[binding_id].rebound:
                    parsers.add(binding_id)

    actions: Set[int] = set()
    for stmt in assignments:
        if not constructs_action(stmt.value, parsers):
            continue
        targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
        for target in targets:
            if isinstance(target, ast.Name):
                binding_id = getattr(target, "_binding", None)
                if binding_id is not None and not table.bindings[binding_id].rebound:
                    actions.add(binding_id)

    def receives_action(call: ast.Call, position: int, name: str) -> bool:
        supplied = (call.args[position] if position < len(call.args) else
                    next((kw.value for kw in call.keywords if kw.arg == name), None))
        if isinstance(supplied, ast.Name):
            return getattr(supplied, "_binding", None) in actions
        return constructs_action(supplied, parsers)

    calls: Dict[int, List[ast.Call]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            binding_id = getattr(node.func, "_binding", None)
            if binding_id is not None:
                calls.setdefault(binding_id, []).append(node)

    found = False
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef) or fn.decorator_list or _is_generator(fn):
            continue
        params = fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs
        if not any(arg.annotation is None for arg in params):
            continue
        callers = calls.get(getattr(fn, "_binding", None), [])
        nodes = list(ast.walk(fn))
        for position, arg in enumerate(params):
            binding_id = getattr(arg, "_binding", None)
            if (arg.annotation is not None or arg.arg in ("self", "cls")
                    or binding_id is None or table.bindings[binding_id].rebound):
                continue
            receivers = {id(node.func.value) for node in nodes
                         if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                         and node.func.attr == "add_parser"
                         and isinstance(node.func.value, ast.Name)
                         and getattr(node.func.value, "_binding", None) == binding_id}
            reads = [node for node in nodes if isinstance(node, ast.Name)
                     and getattr(node, "_binding", None) == binding_id]
            if not receivers or any(id(node) not in receivers for node in reads):
                continue
            if not callers or not all(receives_action(call, position, arg.arg)
                                      for call in callers):
                continue
            arg.annotation = ast.copy_location(ast.Name(id="_SubParsersAction", ctx=ast.Load()), arg)
            arg.annotation._api = cls
            found = True
    return found


def _unquote_annotations(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """An annotation written as text (`-> list["TextContent"]`, or any annotation of a file
    with names imported under `if TYPE_CHECKING:`) is read as the expression it spells, its
    names being the module's."""
    if table is None:
        return
    module_names = {b.name: b.id for b in table.bindings
                    if table.scopes[b.scope].kind == "module" and not b.rebound}

    class Unquote(ast.NodeTransformer):
        def visit_Constant(self, node: ast.Constant) -> ast.AST:
            if not isinstance(node.value, str):
                return node
            try:
                spelled = ast.parse(node.value.strip(), mode="eval").body
            except SyntaxError:
                return node
            for part in ast.walk(spelled):
                ast.copy_location(part, node)
                if isinstance(part, ast.Name) and part.id in module_names:
                    part._binding = module_names[part.id]
            return spelled

        def visit_Subscript(self, node: ast.Subscript) -> ast.AST:
            # the arguments of `Literal[...]` are values, not types
            if _unparse_expr(node.value).split(".")[-1] == "Literal":
                return node
            return self.generic_visit(node)

    def unquoted(annotation: Optional[ast.expr]) -> Optional[ast.expr]:
        if annotation is None or not any(
                isinstance(n, ast.Constant) and isinstance(n.value, str)
                for n in ast.walk(annotation)):
            return annotation
        return Unquote().visit(annotation)

    for node in ast.walk(tree):
        if isinstance(node, ast.arg):
            node.annotation = unquoted(node.annotation)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            node.returns = unquoted(node.returns)
        elif isinstance(node, ast.AnnAssign):
            node.annotation = unquoted(node.annotation)


def _declare_optional_references(tree: ast.Module, table: symbols.SymbolTable, guess: bool) -> bool:
    """Values that hold an object of one class of this file or None, as annotations, constructor calls and
    plain writes show: declared before a local's first binding, read with Python's AttributeError. With `guess`
    (a file translated alone), also a field no annotation declares that every store sets to None or such an object."""
    classes: Dict[str, Optional[ast.ClassDef]] = {}
    for cls in ast.walk(tree):
        if isinstance(cls, ast.ClassDef):
            classes[cls.name] = None if cls.name in classes else cls
    Kind = Optional[Tuple[str, bool]]  # the class, and whether the value may be None
    caught = any(type(node).__name__ in ("Try", "TryStar", "With", "AsyncWith") for node in ast.walk(tree))  # may catch AttributeError
    def is_none(node: Optional[ast.AST]) -> bool:
        return isinstance(node, ast.Constant) and node.value is None
    def bound(node: Optional[ast.AST]) -> Optional[int]:
        return getattr(node, "_binding", None)
    def single(stmt: ast.AST) -> Optional[ast.expr]:
        return stmt.targets[0] if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 else None
    def declared(annotation: Optional[ast.AST]) -> Kind:
        optional = False
        if isinstance(annotation, ast.BinOp) and isinstance(annotation.op, ast.BitOr):
            sides = [side for side in (annotation.left, annotation.right) if not is_none(side)]
            annotation, optional = sides[0] if len(sides) == 1 else None, len(sides) < 2
        elif isinstance(annotation, ast.Subscript) and _unparse_expr(annotation.value).split(".")[-1] == "Optional":
            annotation, optional = annotation.slice, True
        if isinstance(annotation, ast.Name) and classes.get(annotation.id) is not None:
            return annotation.id, optional
        return None
    names: Dict[Optional[int], Kind] = {}  # by binding: parameters, annotated names, loop targets
    items: Dict[Optional[int], Kind] = {}  # by binding: the elements of a declared list
    local: Dict[Optional[int], Kind] = {}  # by binding: other names, as all their bindings show
    fields: Dict[Tuple[str, str], Kind] = {}  # by class and attribute
    results: Dict[Any, Kind] = {}  # by function binding, by class and method, and by definition
    references: Set[str] = set()  # set below
    takes: Dict[Any, List[Kind]] = {}  # by function binding, or by class and method: its parameters
    values: Dict[Optional[int], List[ast.Assign]] = {}  # by binding: its plain assignments
    notes: List[ast.AnnAssign] = []
    for owner in ast.walk(tree):
        method = isinstance(owner, ast.ClassDef)
        for node in ast.iter_child_nodes(owner):
            if isinstance(node, ast.FunctionDef):
                params = node.args.posonlyargs + node.args.args
                for param in params + node.args.kwonlyargs:
                    names[bound(param)] = declared(param.annotation)
                if not node.decorator_list:
                    key = (owner.name, node.name) if method else bound(node)
                    results[key] = results[node] = declared(node.returns)
                    takes[key] = [names[bound(param)] for param in params[method:]]
                    if method and params and params[0].annotation is None:
                        names[bound(params[0])] = (owner.name, False)
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                names[bound(node.target)] = declared(node.annotation)
                if method:
                    fields[owner.name, node.target.id] = declared(node.annotation)
                if isinstance(node.annotation, ast.Subscript) and _unparse_expr(node.annotation.value) == "list":
                    items[bound(node.target)] = declared(node.annotation.slice)
            elif isinstance(node, ast.AnnAssign):
                notes.append(node)
            elif (isinstance(node, ast.For) and bound(node.target) is not None
                  and len(table.bindings[bound(node.target)].sites) == 1):
                names[bound(node.target)] = items.get(bound(node.iter))
            elif isinstance(single(node), ast.Name):
                values.setdefault(bound(single(node)), []).append(node)
    for table_of in (names, items, results, takes, values):
        table_of.pop(None, None)
    def kind(node: Optional[ast.AST]) -> Kind:
        if is_none(node):
            return "", True
        if isinstance(node, ast.Name):
            return names[bound(node)] if bound(node) in names else local.get(bound(node))
        if isinstance(node, ast.Attribute):
            owner = kind(node.value)
            return fields.get((owner[0], node.attr)) if owner else None
        if isinstance(node, ast.Subscript) and not isinstance(node.slice, ast.Slice):
            return items.get(bound(node.value))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            own = (cls := classes.get(node.func.id)) is not None and bound(cls) == bound(node.func)
            return (node.func.id, False) if own else results.get(bound(node.func))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            owner = kind(node.func.value)
            return results.get((owner[0], node.func.attr)) if owner else None
        if isinstance(node, ast.IfExp) and getattr(node, "_choice", ""):
            return node._choice, True
        if (isinstance(node, ast.BoolOp) and len(node.values) == 2 and (first := kind(node.values[0]))
                and first[0] in references and plain(node.values[0]) and path(node.values[0])
                and (other := kind(node.values[1]))
                and other[0] == first[0] and (other[1] or isinstance(node.op, ast.And))):
            return first[0], True  # `x or y` or `x and x.next`, which State writes as a choice
        return None
    def holds(stmts: List[ast.Assign], name: str) -> bool:
        return all((k := kind(stmt.value)) and k[0] in ("", name) for stmt in stmts)
    def shown(stmts: List[ast.Assign]) -> Set[str]:
        return {k[0] for stmt in stmts if (k := kind(stmt.value)) and k[0]}
    for note in notes:
        owner = kind(getattr(note.target, "value", None))
        if owner and isinstance(note.target, ast.Attribute):
            fields[owner[0], note.target.attr] = declared(note.annotation)
    free = {binding: stmts for binding, stmts in values.items()
            if binding not in names and len(table.bindings[binding].sites) == len(stmts)}
    # Classes with a field of their own class: the backend holds these by reference.
    references = {owner for (owner, _), k in fields.items() if k and k[0] == owner}
    def held(node: ast.AST) -> str:
        """The reference class of a value that may be None, or an empty string."""
        return k[0] if (k := kind(node)) and k[1] and k[0] in references else ""
    def plain(node: ast.AST) -> bool:
        """An optional reference to an object without truth hooks: true unless it is None."""
        cls = classes.get(held(node))
        return cls is not None and not cls.bases and not any(
            getattr(n, "name", getattr(n, "id", "")) in ("__bool__", "__len__") for n in ast.walk(cls))
    def path(node: Optional[ast.AST]) -> Tuple[Any, ...]:
        """The binding of a name and the attributes read from it, `a.b.c`; empty for anything else."""
        if isinstance(node, ast.Attribute) and (owner := path(node.value)):
            return owner + (node.attr,)
        return (bound(node),) if isinstance(node, ast.Name) and bound(node) is not None else ()
    def tested(test: ast.expr, present: bool) -> Tuple[Any, ...]:
        """The path `test` shows to hold an object (None, if not `present`), as V narrows it too."""
        if (isinstance(test, ast.Compare) and len(test.ops) == 1 and is_none(test.comparators[0])
                and isinstance(test.ops[0], ast.IsNot if present else ast.Is)):
            test = test.left
        elif not (present and plain(test)):
            return ()
        b = table.bindings[p[0]] if (p := path(test)) else None
        return p if b and not (b.rebound and (b.declared_global or b.declared_nonlocal)) else ()
    known: Set[int] = set()  # values V proves itself: a path under its own None test
    def prove(test: ast.expr, present: bool, region: List[ast.AST]) -> None:
        """Up to the first statement that binds the name or sets an attribute of the path."""
        p = tested(test, present)
        for root in region if p and not (len(p) > 1 and risky(getattr(test, "left", test))) else []:
            stores = [n for n in ast.walk(root) if not isinstance(getattr(n, "ctx", None), ast.Load)
                      and (bound(n) == p[0] or getattr(n, "attr", None) in p[1:])]
            if stores in ([], [single(root)]):
                known.update(id(n) for n in ast.walk(root) if path(n) == p)
            if stores:
                break
    def settle() -> None:
        """Suppose the one class the writes of a name show, then drop each that one of its writes refutes."""
        local.clear()
        changed = True
        while changed:
            changed = False
            for binding, stmts in free.items():
                if binding not in local and len(found := shown(stmts)) == 1:
                    local[binding], changed = (found.pop(), True), True
        while refuted := [b for b, k in local.items() if not holds(free[b], k[0])]:
            for binding in refuted:
                del local[binding]
        for binding, k in local.items():  # outside a function, V types a name by its first value
            writes = free[binding] if table.scopes[table.bindings[binding].scope].kind == "function" else [min(free[binding], key=lambda s: (s.lineno, s.col_offset))]
            local[binding] = (k[0], any(kind(stmt.value)[1] for stmt in writes))
    parents = {id(child): node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    # A field no annotation declares, first set at the top of `__init__`, where every store of its attribute in the file
    # is a plain assignment of None or of an object of one class: neither class takes part in inheritance, no class
    # defines the attribute's name, and nothing reaches attributes by name.
    every = [cls for cls in ast.walk(tree) if isinstance(cls, ast.ClassDef)]
    inherited = {_unparse_expr(base).split(".")[-1] for cls in every for base in cls.bases}
    sealed = {cls.name for cls in tree.body if guess and isinstance(cls, ast.ClassDef) and classes.get(cls.name) is cls
              and not (cls.bases or cls.keywords or cls.decorator_list) and cls.name not in inherited}
    if any("__repr__" in (own := {getattr(f, "name", "") for f in cls.body}) and "__str__" not in own
           and not getattr(cls, "_repr_text", False) for cls in every):
        sealed = set()  # V would show an object of the class as a struct dump
    defined = {getattr(n, "name", None) or getattr(getattr(n, "target", n), "id", "") for cls in every for n in cls.body} | {
        t.id for cls in every for n in cls.body for t in getattr(n, "targets", []) if isinstance(t, ast.Name)}
    stores: Dict[str, List[ast.expr]] = {}  # by attribute: the value of each store, or None for any other kind of store
    for node in ast.walk(tree) if sealed else []:
        if isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load):
            at = parents[id(node)]  # `a.f = b.f = value` stores the value in each
            stores.setdefault(node.attr, []).append(at.value if isinstance(at, ast.Assign) and node in at.targets else None)
        elif {getattr(node, "id", ""), getattr(node, "attr", ""), getattr(node, "name", "")} & {
                "setattr", "getattr", "delattr", "vars", "__dict__", "__setattr__", "__getattr__", "__getattribute__",
                "__delattr__"}:
            sealed = set()
    guessed: Dict[Tuple[str, str], ast.Assign] = {}
    for cls in (classes[name] for name in sealed):
        inits = [f for f in cls.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name == "__init__"]
        params = inits[0].args.posonlyargs + inits[0].args.args if len(inits) == 1 and not inits[0].decorator_list else []
        for stmt in inits[0].body if params and params[0].annotation is None else []:
            target = single(stmt)
            if (isinstance(target, ast.Attribute) and bound(target.value) == bound(params[0]) is not None
                    and (cls.name, target.attr) not in fields and target.attr not in defined
                    and None not in stores[target.attr]):
                guessed.setdefault((cls.name, target.attr), stmt)
    def guesses() -> Dict[Tuple[str, str], Kind]:
        """Each guessed field whose stores show one class, held as that class or None."""
        return {at: (found.pop(), True) for at in guessed if at not in fields
                and len(found := {k[0] for v in stores[at[1]] if (k := kind(v))} - {""}) == 1 and found <= sealed}
    settle()
    while more := guesses():  # suppose, as for names, then drop each field that one of its stores refutes
        fields.update(more)
        settle()
    while refuted := [at for at in guessed if at in fields and not all(
            (k := kind(v)) and k[0] in ("", fields[at][0]) for v in stores[at[1]])]:
        for at in refuted:
            del fields[at]
        settle()
    if guessed:
        references = {owner for (owner, _), k in fields.items() if k and k[0] == owner}
        for at in [at for at in guessed if at in fields and fields[at][0] not in references]:
            del fields[at]  # an object V would copy: left as written
        guessed = {at: stmt for at, stmt in guessed.items() if at in fields}
        settle()
    def clears(nodes: List[ast.AST], init: bool = False) -> Set[Tuple[str, Tuple[Any, ...]]]:
        """The attribute and path of each store or `del` in `nodes` that may leave an attribute None."""
        return {(n.attr, path(n)) for n in nodes if isinstance(n, ast.Attribute) and not isinstance(n.ctx, ast.Load)
                and not ((k := kind(getattr(parents.get(id(n)), "value", None))) and not k[1])
                and not (init and getattr(n.value, "id", "") == "self")}
    def named(nodes: List[ast.AST]) -> Set[str]:
        return {getattr(n, "id", None) or getattr(n, "attr", "") for n in nodes}
    defs = [(getattr(f, "name", "<lambda>"), {a for a, _ in clears(list(ast.walk(f)), getattr(f, "name", "") == "__init__")},
             named(list(ast.walk(f)))) for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))]
    may: Dict[str, Set[str]] = {name: set() for name, _, _ in defs}  # by name: what a function, or one it names, may clear
    while more := [(name, add) for name, own, refs in defs if (add := own.union(*(may[r] for r in refs & may.keys())) - may[name])]:
        for name, add in more:
            may[name] |= add
    def risky(test: ast.expr) -> bool:
        """A field's None test V trusts to the end of its function, that a store through another path or a call may undo."""
        scope, p, start = test, path(test), test
        while not isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.Module)):
            scope = parents.get(id(scope), tree)
            start = scope if start is test and isinstance(scope, (ast.stmt, ast.Lambda)) else start
        at = (start.lineno, start.col_offset)
        after = [n for n in ast.walk(scope) if (getattr(n, "lineno", 0), getattr(n, "col_offset", -1)) >= at]
        calls = (named(after) | {name for name in may if name.startswith("__") or name == "<lambda>"}) & may.keys()
        loops = [m for n in after if n is not start and isinstance(n, (ast.For, ast.AsyncFor, ast.While)) for m in ast.walk(n)]
        return (any(a == test.attr and (q != p or not q) for a, q in clears(after)) or any(test.attr in may[r] for r in calls)
                or any(not isinstance(getattr(n, "ctx", None), ast.Load)  # in a loop, any write to the path
                       and (bound(n) in p[:1] or getattr(n, "attr", None) in p[1:] + (test.attr,)) for n in loops)
                or any(isinstance(n, ast.Call) and (  # a function held in a variable or a field
                    table.bindings[bound(n.func)].kind not in ("import", "function", "class") if bound(n.func) is not None
                    else n.func.attr not in may and bool(kind(n.func.value)) if isinstance(n.func, ast.Attribute)
                    else not isinstance(n.func, ast.Name)) for n in after))
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.IfExp)):
            prove(node.test, True, node.body if isinstance(node, ast.stmt) else [node.body])
        for block in (getattr(node, "body", None), getattr(node, "orelse", None)):
            for at, stmt in enumerate(block if isinstance(block, list) else []):
                if isinstance(stmt, ast.If) and not stmt.orelse and isinstance(stmt.body[-1], ast.Return):
                    prove(stmt.test, False, block[at + 1:])
    # An owner is a class V copies that names or holds a reference class or owner. A file is left as written unless every
    # owner object stays in one place: an attribute through it, a new one bound or returned, or alone in a call for its class.
    owners: Set[str] = set()
    while more := {name for name, cls in classes.items() if cls and name not in references | owners and (references | owners) & (
            {getattr(n, "id", "") for n in ast.walk(cls)} | {k[0] for (o, _), k in fields.items() if o == name and k})}:
        owners |= more
    for node in ast.walk(tree) if owners else []:
        k, at = kind(node), parents.get(id(node))
        if not (k and k[0] in owners) or isinstance(getattr(node, "ctx", None), (ast.Store, ast.Del)):
            continue
        b = table.bindings[bound(node)] if isinstance(node, ast.Name) else None
        made = isinstance(node, ast.Call) or bound(node) in local and table.scopes[b.scope].kind == "function"
        if isinstance(up := at, ast.Return):
            while not isinstance(at, (ast.FunctionDef, ast.AsyncFunctionDef)):
                at = parents[id(at)]
            safe = made and (results.get(at) or ("",))[0] == k[0]
        elif isinstance(up, ast.Call) and node in up.args:
            callee = getattr(up.func, "attr", None) and ((kind(up.func.value) or ("",))[0], up.func.attr)
            want = (takes.get(callee or bound(up.func), []) + [None] * len(up.args))[up.args.index(node)]
            safe = (bool(want) and want[0] == k[0] and not any(isinstance(a, ast.Starred) for a in up.args)
                    and sum((kind(x) or ("",))[0] in owners for x in [*up.args, getattr(up.func, "value", None)]) == 1)
        else:
            to = bound(single(up) or isinstance(up, ast.AnnAssign) and up.target)
            safe = isinstance(up, ast.Attribute) or (
                isinstance(node, ast.Call) and (names.get(to) or local.get(to) or ("",))[0] == k[0]
                and not table.bindings[to].is_param and table.scopes[table.bindings[to].scope].kind != "class")
        if not safe or b and b.captured:
            if guessed:
                return _declare_optional_references(tree, table, guess=False)
            tree._owner_copies = True  # nothing new may build here: a V copy would be read
            return False
    for (owner, attr), stmt in guessed.items():  # declared as a programmer would declare it
        union = ast.BinOp(left=ast.Name(id=fields[owner, attr][0], ctx=ast.Load()), op=ast.BitOr(), right=ast.Constant(value=None))
        body = parents[id(stmt)].body
        body[body.index(stmt)] = ast.fix_missing_locations(ast.copy_location(ast.AnnAssign(
            target=stmt.targets[0], annotation=union, value=stmt.value, simple=0), stmt))
    changed = bool(guessed)
    # A local bound more than once that may be None is declared before V takes its first value's type.
    for scope in table.scopes:
        body = getattr(scope._node, "body", None) if scope.kind == "function" else None
        for stmt in list(body) if isinstance(body, list) else []:
            binding = bound(single(stmt))
            k = local.get(binding)
            if (k and k[1] and k[0] in references and len(free[binding]) > 1
                    and table.bindings[binding].scope == scope.id
                    and stmt is min(free[binding], key=lambda s: (s.lineno, s.col_offset))):
                union = ast.BinOp(left=ast.Name(id=k[0], ctx=ast.Load()), op=ast.BitOr(), right=ast.Constant(value=None))
                note = ast.fix_missing_locations(ast.copy_location(ast.AnnAssign(target=ast.Name(
                    id=stmt.targets[0].id, ctx=ast.Store()), annotation=union, value=ast.Constant(value=None), simple=1), stmt))
                body[body.index(stmt):body.index(stmt) + is_none(stmt.value)] = [note]
                changed = True
    def stated(test: ast.expr) -> ast.expr:
        if isinstance(test, ast.BoolOp):
            test.values = [stated(value) for value in test.values]
        elif isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            test.operand = stated(test.operand)
        elif plain(test):
            return ast.fix_missing_locations(ast.copy_location(ast.Compare(
                left=test, ops=[ast.IsNot()], comparators=[ast.Constant(value=None)]), test))
        return test
    class State(ast.NodeTransformer):
        """`if node:` and `node or other` as the None test Python makes of such an object."""
        def generic_visit(self, node: ast.AST) -> ast.AST:
            if isinstance(node, (ast.If, ast.While, ast.IfExp, ast.Assert)):
                node.test = stated(node.test)
            elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
                node.operand = stated(node.operand)
            elif (isinstance(node, ast.BoolOp) and len(node.values) == 2
                  and plain(node.values[0]) and isinstance(node.values[0], (ast.Name, ast.Attribute))):
                (first, other), k, was = node.values, kind(node), node
                absent = ast.Compare(left=copy.deepcopy(first), ops=[ast.Is()], comparators=[ast.Constant(value=None)])
                if k:  # V types an `if` by its first branch, so an Optional one comes first
                    body, orelse = (other, first) if isinstance(node.op, ast.Or) else (first, other)
                    node = ast.IfExp(test=absent, body=body, orelse=orelse)  # `node and node.next`: None or the other
                    node._choice = k[0]
                elif isinstance(node.op, ast.Or):
                    node = ast.IfExp(test=stated(copy.deepcopy(first)), body=first, orelse=other)
                node = ast.fix_missing_locations(ast.copy_location(node, was))
            return super().generic_visit(node)
    try:
        State().visit(tree)
    except RecursionError:  # an expression nested hundreds deep: the rest is left as written
        pass
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and is_none(node.left) and held(node.comparators[0]) and isinstance(
                node.ops[0], (ast.Is, ast.IsNot, ast.Eq, ast.NotEq)) and len(node.ops) == 1:  # `None is not x`
            node.left, node.comparators = node.comparators[0], [node.left]
        if isinstance(node, ast.Attribute) and not caught and held(node.value) and id(node.value) not in known:
            node._api = "__py2v__.none_attr"
        elif isinstance(node, ast.arg) and (k := names.get(bound(node))) and k[1] and k[0] in references:
            node._local_sequence_rebind = True  # passed as Python passes it, by value
        elif (isinstance(node, ast.Compare) and len(node.ops) == 1 and (a := kind(node.left)) and a[0] in references
              and (b := kind(node.comparators[0])) and (a[0] == b[0] or not b[0] and isinstance(node.left, ast.Attribute)
                                                         and not caught and risky(node.left)
                                                         or not b[0] and getattr(node.left, "_choice", ""))
              and isinstance(node.ops[0], (ast.Is, ast.IsNot) if b[0] else (ast.Is, ast.IsNot, ast.Eq, ast.NotEq))):
            node._same_object = True  # the same object; a field's None test, by a call V cannot narrow
    return changed


def _drop_type_checking_blocks(tree: ast.Module,
                               table: Optional[symbols.SymbolTable]) -> None:
    """`if TYPE_CHECKING:` never runs: only its `else` is the program's.
    (After the passes that read the names it imports for annotations.)"""
    tests = _type_checking_tests(tree, table) if table is not None else set()

    class Drop(ast.NodeTransformer):
        def visit_If(self, node: ast.If) -> Union[ast.If, List[ast.stmt]]:
            self.generic_visit(node)
            return node.orelse if id(node.test) in tests else node

    Drop().visit(tree)


def _mark_runtime_api(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Set `_api` on a call or attribute that reaches the runtime library through the
    file's imports: `datetime.now(...)` after `from datetime import datetime` is
    `datetime.datetime.now`, `timedelta(days=1)` is `datetime.timedelta`, and
    `timezone.utc` is `datetime.timezone.utc`. Only names bound once, by an import.
    (Type inference takes this over when it reads the manifest itself.)"""
    api = _runtime_api()
    if table is None or not api:
        return
    imported: Dict[int, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                binding_id = getattr(alias, "_binding", None)
                if binding_id is not None and alias.name.split(".")[0] in _RUNTIME_API_MODULES + ("os",):
                    # `import a.b` binds `a`; `import a.b as c` binds the whole path
                    imported[binding_id] = alias.name if alias.asname else alias.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            if node.module.split(".")[0] not in _RUNTIME_API_MODULES + ("os",):
                continue
            for alias in node.names:
                binding_id = getattr(alias, "_binding", None)
                if binding_id is not None and alias.name != "*":
                    imported[binding_id] = node.module + "." + alias.name
    imported = {b: q for b, q in imported.items() if not table.bindings[b].rebound}
    ducked = _annotate_database_parameters(tree, table, api)
    ducked = _annotate_namespace_parameters(tree, table) or ducked
    ducked = _annotate_subparser_parameters(tree, table, api) or ducked
    if not imported and not ducked:
        return

    def qualified(node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return imported.get(getattr(node, "_binding", None), "")
        if isinstance(node, ast.Attribute):
            base = qualified(node.value)
            return base + "." + node.attr if base else ""
        return ""

    # A runtime class named in an annotation
    def mark_annotation(annotation: Optional[ast.AST]) -> None:
        if annotation is None:
            return
        for part in ast.walk(annotation):
            if isinstance(part, (ast.Name, ast.Attribute)):
                name = qualified(part)
                if name in _runtime_classes():
                    part._api = name

    for node in ast.walk(tree):
        if isinstance(node, ast.arg):
            mark_annotation(node.annotation)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            mark_annotation(node.returns)
        elif isinstance(node, ast.AnnAssign):
            mark_annotation(node.annotation)

    def standard_stream(node: ast.AST) -> str:
        # `sys.stdout` or `sys.stderr`, where `sys` is the module
        if (isinstance(node, ast.Attribute) and node.attr in ("stdout", "stderr")
                and isinstance(node.value, ast.Name) and node.value.id == "sys"):
            binding_id = getattr(node.value, "_binding", None)
            if binding_id is None or table.bindings[binding_id].kind == "import":
                return node.attr
        return ""

    def environ(node: ast.AST) -> bool:
        return isinstance(node, ast.Attribute) and qualified(node) == "os.environ"

    def environ_call(name: str, args: List[ast.expr], like: ast.AST) -> ast.Call:
        call = ast.Call(func=ast.Name(id="environ", ctx=ast.Load()), args=args, keywords=[])
        for part in (call, call.func):
            ast.copy_location(part, like)
        call._api = name
        return call

    def key_of(node: ast.AST) -> Optional[ast.expr]:
        if (isinstance(node, ast.Subscript) and environ(node.value)
                and not isinstance(node.slice, (ast.Slice, ast.Tuple))):
            return node.slice
        return None

    class Environ(ast.NodeTransformer):
        """`os.environ` used as the mapping it is: each form is the runtime call that reads
        or changes the process environment. `os.environ.get` is marked with the calls."""

        def visit_Assign(self, node: ast.Assign) -> ast.AST:
            key = key_of(node.targets[0]) if len(node.targets) == 1 else None
            if key is None:
                return self.generic_visit(node)
            call = environ_call("os.putenv", [self.visit(key), self.visit(node.value)], node)
            return ast.copy_location(ast.Expr(value=call), node)

        def visit_Delete(self, node: ast.Delete) -> ast.AST:
            keys = [key_of(target) for target in node.targets]
            if any(key is None for key in keys):
                return self.generic_visit(node)
            return [ast.copy_location(ast.Expr(value=environ_call(
                "os.environ.__delitem__", [self.visit(key)], node)), node) for key in keys]

        def visit_Expr(self, node: ast.Expr) -> ast.AST:
            call = node.value
            if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                    and call.func.attr == "pop" and environ(call.func.value)
                    and not call.keywords and len(call.args) in (1, 2)
                    and not isinstance(call.args[0], ast.Starred)):
                # with a default nothing is raised for a name that is not set
                name = "os.unsetenv" if len(call.args) == 2 else "os.environ.__delitem__"
                node.value = environ_call(name, [self.visit(call.args[0])], call)
                return node
            return self.generic_visit(node)

        def visit_Subscript(self, node: ast.Subscript) -> ast.AST:
            key = key_of(node) if isinstance(node.ctx, ast.Load) else None
            if key is None:
                return self.generic_visit(node)
            return environ_call("os.environ.__getitem__", [self.visit(key)], node)

        def visit_Compare(self, node: ast.Compare) -> ast.AST:
            if (len(node.ops) == 1 and isinstance(node.ops[0], (ast.In, ast.NotIn))
                    and environ(node.comparators[0])):
                call = environ_call("os.environ.__contains__", [self.visit(node.left)], node)
                if isinstance(node.ops[0], ast.NotIn):
                    return ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=call), node)
                return call
            return self.generic_visit(node)

        def visit_Call(self, node: ast.Call) -> ast.AST:
            func = node.func
            if isinstance(func, ast.Attribute) and environ(func.value):
                node.args = [self.visit(a) for a in node.args]
                for kw in node.keywords:
                    kw.value = self.visit(kw.value)
                if func.attr == "copy" and not node.args and not node.keywords:
                    return environ_call("os.environ.copy", [], node)
                if func.attr == "setdefault" and len(node.args) == 2 and not node.keywords:
                    return environ_call("os.environ.setdefault", node.args, node)
                if func.attr in ("items", "keys", "values"):
                    func.value = environ_call("os.environ.copy", [], func.value)
                return node
            if (isinstance(func, ast.Name) and func.id == "dict"
                    and getattr(func, "_binding", None) is None and len(node.args) == 1
                    and not node.keywords and environ(node.args[0])):
                return environ_call("os.environ.copy", [], node)
            return self.generic_visit(node)

        def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
            # the mapping itself as a value (`env=os.environ`, `{**os.environ}`): what it holds now
            if environ(node) and isinstance(node.ctx, ast.Load):
                return environ_call("os.environ.copy", [], node)
            return self.generic_visit(node)

    if any(q == "os" or q.startswith("os.environ") for q in imported.values()):
        Environ().visit(tree)

    callees = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            callees.add(id(node.func))
            name = qualified(node.func)
            if name.startswith("logging."):
                # the logging runtime names a standard stream by its name
                for kw in node.keywords:
                    if standard_stream(kw.value):
                        kw.value = ast.copy_location(ast.Constant(value=standard_stream(kw.value)), kw.value)
                node.args = [ast.copy_location(ast.Constant(value=standard_stream(a)), a)
                             if standard_stream(a) else a for a in node.args]
            if name in ("os.environ.get", "os.getenv") and not node.keywords and not any(
                    isinstance(a, ast.Starred) for a in node.args):
                # one name: the value or None; with a default: always text
                if len(node.args) == 2 and isinstance(node.args[1], ast.Constant) \
                        and node.args[1].value is None:
                    node.args = node.args[:1]
                if len(node.args) == 1:
                    node._api = "os.getenv"
                elif len(node.args) == 2:
                    node._api = "os.environ.get"
                continue
            if name.startswith("os.") and name not in ("os.getcwd", "os.path.dirname"):
                # The rest of `os` is still lowered by the backend.
                continue
            if api.get(name, {}).get("kind") in ("function", "constructor"):
                node._api = name
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and id(node) not in callees:
            name = qualified(node)
            if api.get(name, {}).get("kind") == "constant" and not name.startswith("os."):
                node._api = name

    # Methods and properties of runtime objects: the class of a value is known where it
    # comes from a marked call, an annotation, or a name every binding of which gives it
    # the same class.
    def class_of(type_text: str) -> str:
        parts = [p.strip() for p in type_text.split("|") if p.strip() != "None"]
        return parts[0] if len(parts) == 1 and "[" not in parts[0] else ""

    def element_of(type_text: str) -> str:
        text = type_text.strip()
        for head in ("list[", "Iterable[", "Iterator[", "Sequence["):
            if text.startswith(head) and text.endswith("]"):
                return text[len(head):-1]
        return ""

    binding_types: Dict[int, str] = {}
    def annotated(annotation: Optional[ast.AST]) -> str:
        """The runtime class an annotation names, or `list[C]` for a list of one."""
        if annotation is None:
            return ""
        direct = getattr(annotation, "_api", "")
        if direct:
            return direct
        if (isinstance(annotation, ast.Subscript) and isinstance(annotation.value, ast.Name)
                and annotation.value.id in ("list", "List", "Sequence", "Iterable")):
            inner = getattr(annotation.slice, "_api", "")
            return "list[" + inner + "]" if inner else ""
        return ""

    declared_returns = {getattr(fn, "_binding", None): annotated(fn.returns)
                        for fn in ast.walk(tree)
                        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and annotated(fn.returns)}

    def type_of(node: ast.AST) -> str:
        if isinstance(node, ast.Call):
            marked = getattr(node, "_api", "")
            if marked:
                return api[marked].get("returns") or "" if marked in api else ""
            if isinstance(node.func, ast.Attribute):
                cls = class_of(type_of(node.func.value))
                entry = api.get(cls + "." + node.func.attr) if cls in _runtime_classes() else None
                if entry and entry["kind"] == "method":
                    node._api = cls + "." + node.func.attr
                    return entry.get("returns") or ""
            if isinstance(node.func, ast.Name):
                # A function of this file annotated as returning a runtime class
                return declared_returns.get(getattr(node.func, "_binding", None), "")
            return ""
        if isinstance(node, ast.Name):
            return binding_types.get(getattr(node, "_binding", None), "")
        if isinstance(node, ast.Subscript) and not isinstance(node.slice, ast.Slice):
            # one element of a list of runtime objects
            return element_of(type_of(node.value))
        if isinstance(node, ast.List) and node.elts:
            # a display whose elements are all of one runtime class
            classes = {class_of(type_of(e)) for e in node.elts}
            only = next(iter(classes)) if len(classes) == 1 else ""
            return "list[" + only + "]" if only in _runtime_classes() else ""
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            # `path / "name"` is a path
            return "pathlib.Path" if class_of(type_of(node.left)) == "pathlib.Path" else ""
        if isinstance(node, ast.Attribute):
            cls = class_of(type_of(node.value))
            entry = api.get(cls + "." + node.attr) if cls in _runtime_classes() else None
            if entry and entry["kind"] == "property" and id(node) not in callees:
                node._api = cls + "." + node.attr
                return entry.get("returns") or ""
        return ""

    for _ in range(4):
        seen: Dict[int, Set[str]] = {}

        def bind(target: ast.AST, type_text: str) -> None:
            binding_id = getattr(target, "_binding", None) if isinstance(target, ast.Name) else None
            if binding_id is not None:
                seen.setdefault(binding_id, set()).add(type_text)

        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                bind(node.targets[0], type_of(node.value))
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                bind(node.target, getattr(node.annotation, "_api", "") or type_of(node.value))
            elif isinstance(node, ast.arg):
                binding_id = getattr(node, "_binding", None)
                if binding_id is not None:
                    seen.setdefault(binding_id, set()).add(annotated(node.annotation))
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                for item in node.items:
                    if item.optional_vars is not None:
                        bind(item.optional_vars, type_of(item.context_expr))
            elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
                bind(node.target, element_of(type_of(node.iter)))
        settled = {b: next(iter(ts)) for b, ts in seen.items()
                   if len(ts) == 1 and next(iter(ts)) and len(table.bindings[b].sites) <= 1
                   or (len(ts) == 1 and next(iter(ts)) and not table.bindings[b].is_param
                       and not table.bindings[b].declared_global)}
        if settled == binding_types:
            break
        binding_types = settled
    for node in ast.walk(tree):
        if isinstance(node, (ast.Call, ast.Attribute)):
            type_of(node)
    # for `_declare_block_locals`: the names that hold a runtime object, by binding
    tree._runtime_binding_types = dict(binding_types)

    def row_item(row: ast.expr, index: int, like: ast.AST) -> ast.Call:
        key = ast.Constant(value=index)
        call = ast.Call(func=ast.Attribute(value=row, attr="get", ctx=ast.Load()),
                        args=[key], keywords=[])
        for part in (key, call, call.func):
            ast.copy_location(part, like)
        call._api = "sqlite3.Row.__getitem__"
        call._dynamic = True
        return call

    def plain_names(target: ast.AST) -> List[ast.Name]:
        elts = target.elts if isinstance(target, (ast.Tuple, ast.List)) else []
        return list(elts) if elts and all(isinstance(e, ast.Name) for e in elts) else []

    row_counter = [0]

    class RowUnpack(ast.NodeTransformer):
        """`a, b = row` and `for a, b in rows` on database rows: each name is given its
        column, as a row is not a V tuple."""

        def visit_Assign(self, node: ast.Assign) -> Any:
            self.generic_visit(node)
            names = plain_names(node.targets[0]) if len(node.targets) == 1 else []
            if (not names or not isinstance(node.value, ast.Name)
                    or class_of(type_of(node.value)) != "sqlite3.Row"):
                return node
            made = []
            for index, name in enumerate(names):
                source = ast.copy_location(ast.Name(id=node.value.id, ctx=ast.Load()), node.value)
                source._binding = getattr(node.value, "_binding", None)
                if "None" in type_of(node.value):
                    source._api = "sqlite3.must_row"
                made.append(ast.copy_location(
                    ast.Assign(targets=[name], value=row_item(source, index, node)), node))
            return made

        def visit_For(self, node: ast.For) -> Any:
            self.generic_visit(node)
            names = plain_names(node.target)
            if not names or class_of(element_of(type_of(node.iter))) != "sqlite3.Row":
                return node
            row_counter[0] += 1
            row = f"py2v_row{row_counter[0]}"
            node.body[0:0] = [ast.copy_location(ast.Assign(
                targets=[name],
                value=row_item(ast.copy_location(ast.Name(id=row, ctx=ast.Load()), node), index, node)),
                node) for index, name in enumerate(names)]
            node.target = ast.copy_location(ast.Name(id=row, ctx=ast.Store()), node.target)
            return node

    RowUnpack().visit(tree)

    # A runtime object that may be None, used as a condition: it is true when it is there.
    def optional_row(node: ast.AST) -> bool:
        # a name or a call that gives a runtime object or None (a row, a regex match)
        if not isinstance(node, (ast.Name, ast.Call)):
            return False
        text = type_of(node)
        return "None" in text.split("|")[-1] and class_of(text) in _runtime_classes()

    def stated(test: ast.expr) -> ast.expr:
        if isinstance(test, ast.BoolOp):
            test.values = [stated(v) for v in test.values]
        elif isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
            if optional_row(test.operand):
                nothing = ast.copy_location(ast.Constant(value=None), test)
                return ast.copy_location(ast.Compare(left=test.operand, ops=[ast.Is()],
                                                     comparators=[nothing]), test)
            test.operand = stated(test.operand)
        elif optional_row(test):
            nothing = ast.copy_location(ast.Constant(value=None), test)
            return ast.copy_location(ast.Compare(left=test, ops=[ast.IsNot()],
                                                 comparators=[nothing]), test)
        return test

    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.IfExp, ast.Assert)):
            node.test = stated(node.test)
        elif isinstance(node, ast.comprehension):
            node.ifs = [stated(test) for test in node.ifs]

    class Truth(ast.NodeTransformer):
        """`bool(x)` of such a value is whether it is there."""

        def visit_Call(self, node: ast.Call) -> ast.AST:
            self.generic_visit(node)
            if (isinstance(node.func, ast.Name) and node.func.id == "bool"
                    and getattr(node.func, "_binding", None) is None and len(node.args) == 1
                    and not node.keywords and optional_row(node.args[0])):
                nothing = ast.copy_location(ast.Constant(value=None), node)
                return ast.copy_location(ast.Compare(left=node.args[0], ops=[ast.IsNot()],
                                                     comparators=[nothing]), node)
            return node

    Truth().visit(tree)

    # `row[0]` and `row["name"]` on a database row are its `get` and `by_name`
    class RowIndex(ast.NodeTransformer):
        def visit_Subscript(self, node: ast.Subscript) -> ast.AST:
            self.generic_visit(node)
            if not isinstance(node.ctx, ast.Load) or class_of(type_of(node.value)) != "sqlite3.Row":
                return node
            key = node.slice
            if isinstance(key, ast.Constant) and isinstance(key.value, str):
                method = "by_name"
            elif isinstance(key, ast.Slice):
                return node
            else:
                method = "__getitem__"
            if isinstance(node.value, ast.Name) and "None" in type_of(node.value):
                # a name that may hold None: the backend unwraps it where it is indexed
                node.value._api = "sqlite3.must_row"
            call = ast.Call(func=ast.Attribute(value=node.value, attr="get", ctx=ast.Load()),
                            args=[key], keywords=[])
            ast.copy_location(call, node)
            ast.copy_location(call.func, node)
            call._api = "sqlite3.Row." + method
            call._dynamic = True
            return call

    RowIndex().visit(tree)

    # subprocess. `stdout` and `stderr` of a finished process are str when the call asked
    # for text, bytes otherwise, None when not captured. Where every `subprocess.run` of
    # the file asks for text they are read as text; elsewhere as runtime values.
    runs = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
            and getattr(n, "_api", "") in ("subprocess.run", "subprocess.Popen", "subprocess.check_output")]

    def asks_for_text(call: ast.Call) -> bool:
        for kw in call.keywords:
            if kw.arg in ("text", "universal_newlines") and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                return True
            if kw.arg == "encoding":
                return True
        return False

    all_text = bool(runs) and all(asks_for_text(c) for c in runs)

    class ProcessText(ast.NodeTransformer):
        def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
            self.generic_visit(node)
            if getattr(node, "_api", "") not in ("subprocess.CompletedProcess.stdout",
                                                "subprocess.CompletedProcess.stderr"):
                return node
            if not all_text:
                node._dynamic = True
                return node
            call = ast.Call(func=ast.Attribute(value=node.value, attr=node.attr + "_text", ctx=ast.Load()),
                            args=[], keywords=[])
            ast.copy_location(call, node)
            ast.copy_location(call.func, node)
            call._api = node._api + "_text"
            call._api_returns = "str"
            return call

    if runs:
        ProcessText().visit(tree)

    # argparse. Each `add_argument` of the file says what an attribute of the parsed
    # namespace holds: its name (dest) and whether it is a str, an int, a float, a bool, a
    # list of str, or something that may be None (then it is read as a runtime value).
    dests: Dict[str, Set[str]] = {}

    def constant_text(node: Optional[ast.AST]) -> Optional[str]:
        return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None

    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and getattr(node, "_api", "").endswith(".add_argument")):
            continue
        names = [constant_text(a) for a in node.args]
        if not names or any(n is None for n in names):
            node._api = ""  # computed option names: left to the older lowering
            continue
        keywords = {k.arg: k.value for k in node.keywords if k.arg is not None}
        longs = [n for n in names if n.startswith("--")]
        dest = constant_text(keywords.get("dest")) or (
            longs[0][2:] if longs else names[0].lstrip("-")).replace("-", "_")
        positional = not names[0].startswith("-")
        action = constant_text(keywords.get("action")) or "store"
        nargs = keywords.get("nargs")
        declared = keywords.get("type")
        default = keywords.get("default")
        has_default = default is not None and not (
            isinstance(default, ast.Constant) and default.value is None)
        required = isinstance(keywords.get("required"), ast.Constant) and keywords["required"].value is True
        if action in ("store_true", "store_false"):
            kind = "bool"
        elif action == "count":
            kind = "int" if has_default else "value"
        elif action == "append" or (nargs is not None and constant_text(nargs) != "?"):
            always = has_default or (positional and constant_text(nargs) in ("+", None)) or required
            kind = "strings" if always and (declared is None or _unparse_expr(declared) == "str") else "value"
        elif not (has_default or required or (positional and nargs is None)):
            kind = "value"  # None when the option is absent
        elif declared is None or _unparse_expr(declared) == "str":
            kind = "str"
        elif _unparse_expr(declared) in ("int", "float"):
            kind = _unparse_expr(declared)
        else:
            kind = "value"
        dests.setdefault(dest, set()).add(kind)
        # the option strings as one list, and the values the runtime takes as runtime values
        packed = ast.List(elts=list(node.args), ctx=ast.Load())
        ast.copy_location(packed, node)
        node.args = [packed]
        for kw in node.keywords:
            if kw.arg in ("default", "const"):
                kw.value = _runtime_call("box", [kw.value], kw.value)
            elif kw.arg == "choices" and isinstance(kw.value, (ast.List, ast.Tuple)):
                kw.value = ast.copy_location(ast.List(
                    elts=[_runtime_call("box", [e], e) for e in kw.value.elts], ctx=ast.Load()), kw.value)

    accessors = {"str": "get_str", "int": "get_int", "float": "get_float", "bool": "get_bool",
                 "strings": "get_strings", "value": "require"}

    class NamespaceAttribute(ast.NodeTransformer):
        def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
            is_namespace = (isinstance(node.ctx, ast.Load) and id(node) not in callees
                            and class_of(type_of(node.value)) == "argparse.Namespace")
            self.generic_visit(node)
            if not is_namespace:
                return node
            kinds = dests.get(node.attr, set())
            kind = next(iter(kinds)) if len(kinds) == 1 else "value"
            call = ast.Call(func=ast.Attribute(value=node.value, attr=accessors[kind], ctx=ast.Load()),
                            args=[ast.Constant(value=node.attr)], keywords=[])
            for part in ast.walk(call):
                if not hasattr(part, "lineno"):
                    ast.copy_location(part, node)
            call._api = "argparse.Namespace." + accessors[kind]
            if kind == "value":
                call._dynamic = True
                return call
            call._api_returns = {"strings": ""}.get(kind, kind)
            if kind != "int":
                return call
            # the runtime's integers are 64-bit values of their own type
            whole = ast.Call(func=ast.Name(id="int", ctx=ast.Load()), args=[call], keywords=[])
            ast.copy_location(whole, node)
            ast.copy_location(whole.func, node)
            return whole

    if dests:
        NamespaceAttribute().visit(tree)

    # `path / part` is `path.joinpath(part)`; a part that is itself a path joins as its text
    class PathJoin(ast.NodeTransformer):
        def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
            is_join = isinstance(node.op, ast.Div) and type_of(node) == "pathlib.Path"
            right_is_path = is_join and class_of(type_of(node.right)) == "pathlib.Path"
            self.generic_visit(node)
            if not is_join:
                return node
            part = node.right
            if right_is_path:
                part = ast.Call(func=ast.Name(id="str", ctx=ast.Load()), args=[part], keywords=[])
                ast.copy_location(part, node.right)
                ast.copy_location(part.func, node.right)
                part._api = "pathlib.Path.__str__"
            call = ast.Call(func=ast.Attribute(value=node.left, attr="joinpath", ctx=ast.Load()),
                            args=[part], keywords=[])
            ast.copy_location(call, node)
            ast.copy_location(call.func, node)
            call._api = "pathlib.Path.joinpath"
            return call

    PathJoin().visit(tree)
    for node in ast.walk(tree):
        marked = getattr(node, "_api", "")
        if marked in api and isinstance(node, (ast.Call, ast.Attribute)):
            node._api_returns = api[marked].get("returns") or ""
            if node._api_returns == "Any" and isinstance(node, ast.Call):
                # what the runtime gives back as a value of no stated type (`json.loads`)
                node._dynamic = True


def _mark_dynamic_isinstance_types(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Keep runtime type objects out of V's static `is Type` position.

    A parameter or captured value remains a runtime object even when its Python
    name starts with a capital letter. Attributes of such values are dynamic too.
    Class declarations, unchanged imports, and unresolved builtin names retain
    the existing static-type lowering.
    """
    if table is None:
        return

    def static_type(node: ast.expr) -> bool:
        if isinstance(node, ast.Name):
            bid = getattr(node, "_binding", None)
            if bid is None:
                return True
            binding = table.bindings[bid]
            return binding.kind in ("class", "import") and not binding.rebound
        if isinstance(node, ast.Attribute):
            return static_type(node.value)
        if isinstance(node, ast.Tuple):
            return all(isinstance(part, (ast.Name, ast.Attribute)) and static_type(part)
                       for part in node.elts)
        return False

    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "isinstance" and len(node.args) == 2
                and getattr(node.func, "_binding", None) is None):
            node._isinstance_dynamic_types = not static_type(node.args[1])


def _mark_isinstance_inferred(tree: ast.Module, table: Optional[symbols.SymbolTable],
                              facts: Optional[infer.TypeFacts]) -> None:
    """Set `_subject_class` on `isinstance(name, ...)` when every value the code gives the
    name has one of the six plain types. `_mark_isinstance_subjects` covers annotated
    parameters; this covers the names whose type the code itself shows."""
    if table is None or facts is None:
        return
    plain = ("int", "float", "str", "bool", "list", "dict")
    if any(b.name in plain + ("isinstance",) for b in table.bindings):
        return
    inferred = {b["id"]: b.get("inferred") for b in facts.bindings}
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "isinstance" and len(node.args) == 2
                and not node.keywords and isinstance(node.args[0], ast.Name)):
            continue
        if getattr(node, "_subject_class", ""):
            continue
        type_id = inferred.get(getattr(node.args[0], "_binding", None))
        if type_id is None:
            continue
        kind = facts.types[type_id]["k"]
        if kind in plain:
            node._subject_class = kind


def _annotation_node(text: str, like: ast.AST) -> ast.expr:
    annotation = ast.parse(text, mode="eval").body
    for part in ast.walk(annotation):
        ast.copy_location(part, like)
    return annotation


def _parameterize_bare_containers(tree: ast.Module, table: Optional[symbols.SymbolTable],
                                  facts: Optional[infer.TypeFacts]) -> None:
    """Give a parameter annotated with a bare `list` or `dict` the element types the code
    shows for it (`xs: list` called with `[1, 2]` becomes `xs: list[int]`)."""
    if table is None or facts is None:
        return
    known = {b["id"]: b.get("inferred") for b in facts.bindings}
    for node in ast.walk(tree):
        if not (isinstance(node, ast.arg) and isinstance(node.annotation, ast.Name)
                and node.annotation.id in ("list", "dict", "List", "Dict")):
            continue
        type_id = known.get(getattr(node, "_binding", None))
        if type_id is None:
            continue
        text = _annotation_for_type(facts.types, type_id)
        if text and text.lower().startswith(node.annotation.id.lower() + "["):
            node.annotation = _annotation_node(text, node.annotation)
    # The same for a return annotated with a bare `list` or `dict`.
    returns = {f["scope"]: f.get("ret_inferred") for f in facts.functions}
    for node in ast.walk(tree):
        if not (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and isinstance(node.returns, ast.Name)
                and node.returns.id in ("list", "dict", "List", "Dict")):
            continue
        type_id = returns.get(getattr(node, "_scope_id", None))
        if type_id is None:
            continue
        text = _annotation_for_type(facts.types, type_id)
        if text and text.lower().startswith(node.returns.id.lower() + "["):
            node.returns = _annotation_node(text, node.returns)


def _empty_field_annotations(tree: ast.Module, facts: infer.TypeFacts) -> Dict[int, str]:
    """For each `self.attr = []` or `self.attr = {}` in a method of a class without bases,
    the annotation that spells the field's type when inference knows all of it and the
    class does not declare the field itself. Keyed by id() of the assignment."""
    by_class = {c["binding"]: c for c in facts.classes}
    found: Dict[int, str] = {}
    first_set = set()
    module_types = {
        stmt.target._binding: _annotation_to_str(stmt.annotation).replace("typing.", "")
        for stmt in tree.body
        if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name)
        and hasattr(stmt.target, "_binding")
    }

    def unsigned_value(value: ast.expr, callable_bindings: Set[int]) -> bool:
        if isinstance(value, ast.Name):
            return module_types.get(getattr(value, "_binding", None)) == "u64"
        if isinstance(value, ast.Constant):
            return type(value.value) is int and 2**63 <= value.value < 2**64
        if isinstance(value, ast.Subscript) and isinstance(value.value, ast.Name):
            container = module_types.get(getattr(value.value, "_binding", None))
            return container in ("list[u64]", "List[u64]") and not isinstance(value.slice, (ast.Slice, ast.Tuple))
        if isinstance(value, ast.BinOp) and isinstance(value.op, (ast.BitAnd, ast.BitOr, ast.BitXor)):
            return unsigned_value(value.left, callable_bindings) and unsigned_value(
                value.right, callable_bindings)
        return (isinstance(value, ast.Call) and isinstance(value.func, ast.Name)
                and getattr(value.func, "_binding", None) in callable_bindings)

    def unsigned_callable(arg: ast.arg) -> bool:
        annotation = arg.annotation
        return (isinstance(annotation, ast.Subscript)
                and _annotation_to_str(annotation.value).split(".")[-1] == "Callable"
                and isinstance(annotation.slice, ast.Tuple) and len(annotation.slice.elts) == 2
                and _annotation_to_str(annotation.slice.elts[1]) == "u64")

    def statements(node: ast.AST):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                continue
            yield child
            yield from statements(child)

    for cls in ast.walk(tree):
        if not isinstance(cls, ast.ClassDef) or cls.bases or cls.keywords:
            continue
        fact = by_class.get(getattr(cls, "_binding", None))
        if fact is None:
            continue
        declared = fact.get("fields_declared", {})
        known = fact.get("fields_assumed", fact["fields"])
        writes: Dict[str, List[Tuple[ast.Assign, bool]]] = {}
        for method in cls.body:
            if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if method.decorator_list or not method.args.args:
                continue
            receiver = method.args.args[0].arg
            receiver_binding = getattr(method.args.args[0], "_binding", None)
            callable_bindings = {arg._binding for arg in _all_args(method.args)
                                 if hasattr(arg, "_binding") and unsigned_callable(arg)}
            for stmt in statements(method):
                if not (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1):
                    continue
                target = stmt.targets[0]
                if not (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name)
                        and target.value.id == receiver):
                    continue
                if target.attr in declared:
                    continue
                wide = unsigned_value(stmt.value, callable_bindings)
                if receiver_binding is not None and getattr(target.value, "_binding", None) == receiver_binding:
                    writes.setdefault(target.attr, []).append((stmt, wide))
                # Any other value: only where the field is first set, in `__init__`.
                if not _is_empty_container(stmt.value):
                    if method.name != "__init__" or (id(cls), target.attr) in first_set:
                        continue
                    first_set.add((id(cls), target.attr))
                value = stmt.value
                if isinstance(value, ast.List) and value.elts and all(
                        unsigned_value(element, callable_bindings) for element in value.elts):
                    text = "list[u64]"
                elif target.attr in known:
                    text = _annotation_for_type(facts.types, known[target.attr])
                else:
                    continue
                if text is None and isinstance(stmt.value, ast.List) and not stmt.value.elts:
                    # Elements not of one known type: runtime values. The uses of the field
                    # are marked for `_lower_dynamic_values`.
                    text = "list[Any]"
                    for use in ast.walk(cls):
                        if (isinstance(use, ast.Attribute) and use.attr == target.attr
                                and isinstance(use.value, ast.Name) and use.value.id == receiver):
                            use._any_list = True
                if text is not None:
                    found[id(stmt)] = text
        for sites in writes.values():
            if all(wide for _, wide in sites):
                found[id(sites[0][0])] = "u64"
    return found


def _lower_local_dict_methods(tree: ast.Module, table: Optional[symbols.SymbolTable]) -> None:
    """Lower literal updates and proven-present pops on a fresh, unaliased local dict."""
    if table is None:
        return

    def literal_types(node: Optional[ast.expr]) -> Optional[Tuple[type, type]]:
        if not isinstance(node, ast.Dict) or not node.keys:
            return None
        key, value = node.keys[0], node.values[0]
        if not isinstance(key, ast.Constant) or not isinstance(value, ast.Constant):
            return None
        key_type, value_type = type(key.value), type(value.value)
        if key_type not in (str, int) or value_type not in (str, int, bool, float):
            return None
        if not all(isinstance(k, ast.Constant) and type(k.value) is key_type for k in node.keys):
            return None
        if (len({k.value for k in node.keys}) != len(node.keys)
                or not all(isinstance(v, ast.Constant) and type(v.value) is value_type
                           for v in node.values)):
            return None
        return key_type, value_type

    for fn in list(ast.walk(tree)):
        if not isinstance(fn, ast.FunctionDef):
            continue
        known: Dict[int, Tuple[Tuple[type, type], Set[Union[str, int]]]] = {}
        body: List[ast.stmt] = []
        for stmt in fn.body:
            body.append(stmt)
            value = stmt.value if isinstance(stmt, (ast.Assign, ast.Expr)) else None
            target = stmt.targets[0] if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 else None
            if isinstance(target, ast.Name) and (binding := getattr(target, "_binding", None)) is not None:
                local = table.bindings[binding]
                if (local.scope == target._scope and not local.captured and not local.rebound
                        and (types := literal_types(value)) is not None):
                    known[binding] = (types, {k.value for k in value.keys})
                    continue
            if not known:
                continue
            allowed: Set[int] = set()
            calls = [node for node in ast.walk(stmt) if isinstance(node, ast.Call) and not node.keywords]
            snapshots = {id(call.args[0]) for call in calls if isinstance(call.func, ast.Name)
                         and call.func.id == "list" and getattr(call.func, "_binding", None) is None
                         and len(call.args) == 1}
            for call in calls:
                func = call.func
                if (isinstance(func, ast.Name) and func.id == "print"
                        and getattr(func, "_binding", None) is None):
                    allowed.update(id(arg) for arg in call.args if isinstance(arg, ast.Name))
                if not isinstance(func, ast.Attribute) or not isinstance(func.value, ast.Name):
                    continue
                receiver = func.value
                binding = getattr(receiver, "_binding", None)
                if binding not in known:
                    continue
                types, keys = known[binding]
                if ((func.attr in ("keys", "values") and not call.args and id(call) in snapshots)
                        or (func.attr == "get" and 1 <= len(call.args) <= 2
                            and all(isinstance(arg, ast.Constant) for arg in call.args))):
                    allowed.add(id(receiver))
                if call is not value or len(call.args) != 1:
                    continue
                arg = call.args[0]
                if (func.attr == "pop" and (isinstance(target, ast.Name) or isinstance(stmt, ast.Expr))
                        and isinstance(arg, ast.Constant) and type(arg.value) is types[0]
                        and arg.value in keys):
                    call._api = "__py2v__.native_map_pop"
                    keys.remove(arg.value)
                    allowed.add(id(receiver))
                if func.attr == "update" and isinstance(stmt, ast.Expr) and literal_types(arg) == types:
                    # Constant entries can be stored in source order without a second map.
                    body.pop()
                    for key, item in zip(arg.keys, arg.values):
                        subscript = ast.copy_location(
                            ast.Subscript(value=copy.copy(receiver), slice=key, ctx=ast.Store()), stmt)
                        body.append(ast.copy_location(ast.Assign(targets=[subscript], value=item), stmt))
                        keys.add(key.value)
                    allowed.add(id(receiver))
            for node in ast.walk(stmt):
                if isinstance(node, ast.Name) and id(node) not in allowed:
                    known.pop(getattr(node, "_binding", None), None)
        fn.body = body


def _mark_nested_comprehensions(tree: ast.Module, table: Optional[symbols.SymbolTable],
                                facts: Optional[infer.TypeFacts]) -> None:
    """Mark accesses that cross a comprehension scope, using resolved binding IDs."""
    if table is None:
        return
    kinds = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
    stack = []
    affected = {}
    users = {}
    # A call returning a literal cannot observe an argument's representation.
    ignored = set()
    fallible = set()
    for stmt in tree.body:
        bound = table.binding(0, stmt.name) if isinstance(stmt, ast.FunctionDef) else None
        if bound is not None and getattr(stmt, "_raises", False):
            fallible.add(bound.id)
        if (isinstance(stmt, ast.FunctionDef) and len(stmt.body) == 1
                and isinstance(stmt.body[0], ast.Return) and not stmt.decorator_list
                and len(stmt.args.posonlyargs + stmt.args.args) == 1
                and not stmt.args.kwonlyargs and stmt.args.vararg is None and stmt.args.kwarg is None):
            result = stmt.body[0].value
            if (bound is not None and len(bound.sites) == 1
                    and (isinstance(result, ast.Constant) or isinstance(result, (ast.List, ast.Tuple))
                         and all(isinstance(item, ast.Constant) for item in result.elts))):
                ignored.add(bound.id)

    def mark(gen, flag):
        if not hasattr(gen, "_nested_scope"):
            gen._nested_scope = set()
        gen._nested_scope.add(flag)

    def visit(node, parent=None):
        if fallible or isinstance(node, kinds):
            users[node] = parent
        if isinstance(node, kinds):
            first, *rest = node.generators
            # Python evaluates the first iterable in the enclosing scope.
            visit(first.iter, node)
            targets = {n._binding for gen in node.generators for n in ast.walk(gen.target)
                       if isinstance(n, ast.Name) and getattr(n, "_binding", None) is not None}
            stack.append((node, targets, "filter"))
            for index, gen in enumerate(node.generators):
                if index:
                    stack[-1] = (node, targets, "iterable")
                    visit(gen.iter, node)
                stack[-1] = (node, targets, "filter")
                for test in gen.ifs:
                    visit(test, node)
            stack[-1] = (node, targets, "element")
            for part in ([node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt]):
                if part is not None:
                    visit(part, node)
            stack.pop()
            if hasattr(first, "_nested_scope"):
                affected[node] = parent
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            binding = getattr(node, "_binding", None)
            for index, (outer, targets, part) in enumerate(stack[:-1]):
                if binding in targets:
                    mark(outer.generators[0], part)
                    for inner, _, _ in stack[index + 1:]:
                        mark(inner.generators[0], "capture")
                    break
        else:
            for child in ast.iter_child_nodes(node):
                visit(child, node)

    visit(tree)

    def item_kind(node):
        typ = getattr(node, "_type", None)
        return facts.types[typ]["k"] if facts is not None and typ is not None else ""

    def size_only(node):
        parent = users[node]
        while isinstance(parent, ast.ListComp) and parent.elt is node:
            node, parent = parent, users[parent]
        return (isinstance(parent, ast.Call) and isinstance(parent.func, ast.Name)
                and parent.func.id == "len" and getattr(parent.func, "_binding", None) is None
                and parent.args == [node] and not parent.keywords)

    def needs_handler(node):
        if not fallible or not any(isinstance(part, ast.Call) and isinstance(part.func, ast.Name)
                                   and getattr(part.func, "_binding", None) in fallible
                                   for part in ast.walk(node)):
            return False
        while (parent := users.get(node)) is not None:
            if isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                return False
            if isinstance(parent, (ast.Try, ast.TryStar)) and parent.handlers and node in parent.body:
                return True
            node = parent
        return False

    nested_displays, catches = set(), any(isinstance(n, (ast.Try, ast.TryStar)) and n.handlers for n in ast.walk(tree))
    for node, parent in affected.items():
        if isinstance(node, ast.ListComp) and isinstance(parent, (ast.Assign, ast.AnnAssign)):
            targets = parent.targets if isinstance(parent, ast.Assign) else [parent.target]
            nested_displays.update(t._binding for t in targets if isinstance(t, ast.Name)
                                   and getattr(t, "_binding", None) is not None
                                   and len(table.bindings[t._binding].sites) == 1)
        callee = (parent.func if isinstance(parent, ast.Call) and isinstance(parent.func, ast.Name)
                  and parent.args == [node] and not parent.keywords else None)
        binding = getattr(callee, "_binding", None)
        builtin = callee.id if callee is not None and binding is None else ""
        join = (isinstance(parent, ast.Call) and isinstance(parent.func, ast.Attribute)
                and parent.func.attr == "join" and item_kind(parent.func.value) == "str"
                and parent.args == [node] and not parent.keywords)
        membership = (isinstance(parent, ast.Compare) and parent.comparators == [node]
                      and isinstance(parent.ops[0], (ast.In, ast.NotIn)))
        if (needs_handler(node) or (catches and any(isinstance(n, ast.Subscript) and not isinstance(n.slice, ast.Slice) for n in ast.walk(node)))
                or any(isinstance(n, (ast.NamedExpr, ast.Lambda, ast.Await, ast.Starred)) for n in ast.walk(node))
                or isinstance(node, ast.ListComp) and isinstance(node.elt, ast.Tuple)
                and not size_only(node)
                or isinstance(node, ast.SetComp) and (item_kind(node.elt) not in ("str", "int", "bool")
                or builtin not in ("len", "sorted", "all", "any", "sum", "min", "max")
                and not membership and binding not in ignored)
                or isinstance(node, ast.GeneratorExp) and not join
                and builtin not in ("all", "any", "sum", "min", "max", "list", "tuple")
                and binding not in ignored):
            mark(node.generators[0], "refuse")
        elif isinstance(node, ast.GeneratorExp) and binding in ignored:
            mark(node.generators[0], "unused")
    if nested_displays:
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and getattr(node, "_binding", None) in nested_displays:
                node._nested_text_shape = "nested_display"

    for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):
        for store, ret in zip(fn.body, fn.body[1:]):
            if not (isinstance(ret, ast.Return) and ret.value in affected
                    and isinstance(store, ast.Assign) and len(store.targets) == 1):
                continue
            target, cast = store.targets[0], store.value
            binding = getattr(target, "_binding", None)
            if not (isinstance(target, ast.Name) and binding is not None
                    and table.bindings[binding].scope == getattr(fn, "_scope_id", None) and not table.bindings[binding].declared_nonlocal
                    and isinstance(cast, ast.Call) and isinstance(cast.func, ast.Name)
                    and cast.func.id == "float" and getattr(cast.func, "_binding", None) is None
                    and len(cast.args) == 1 and not cast.keywords):
                continue
            for load in ast.walk(ret.value):
                if isinstance(load, ast.Name) and getattr(load, "_binding", None) == binding:
                    load._nested_text_shape = "cast_float"


def _loop_comprehensions(tree: ast.Module, facts: Optional[infer.TypeFacts]) -> None:
    """A comprehension the backend's `.filter(...).map(...)` form cannot say becomes the
    loop a V programmer writes: one that unpacks its items (`for k, v in d.items()`) or has
    more than one `for`. In a function, before the statement that uses it:

        names = [k for k, v in ranks.items() if v == rank]

    is `names: list[str] = []` and a `for` with an `if` that appends. Done where inference
    knows the whole type of what is collected, where the comprehension is evaluated exactly
    once and before anything else of its statement that could matter, and where its loop
    names are not names of the function."""
    if facts is None:
        return
    counter = [0]
    reserved_names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    reserved_names.update(n.arg for n in ast.walk(tree) if isinstance(n, ast.arg))
    reserved_names.update(n.name for n in ast.walk(tree)
                          if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
    # A module assignment to sorted() hides the builtin inside functions too.
    sorted_shadowed_by_assignment = any(
        isinstance(stmt, (ast.Assign, ast.AnnAssign))
        and any(isinstance(t, ast.Name) and t.id == "sorted"
                for target in (stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target])
                for t in ast.walk(target))
        for stmt in tree.body)
    if sorted_shadowed_by_assignment:
        for call in ast.walk(tree):
            if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                    and call.func.id == "sorted" and len(call.args) == 1
                    and not call.keywords
                    and isinstance(call.args[0], ast.Call)
                    and isinstance(call.args[0].func, ast.Name)
                    and call.args[0].func.id == "set"):
                call._api = "__py2v__.unsupported_shadowed_sorted"
    # a set comprehension is lowered through the builtin `set`, so no binding may hide it
    set_hidden = any(
        isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == "set"
        or isinstance(n, ast.arg) and n.arg == "set"
        or isinstance(n, ast.Name) and n.id == "set" and not isinstance(n.ctx, ast.Load)
        or isinstance(n, (ast.Import, ast.ImportFrom)) and any(
            (a.asname or a.name).split(".")[0] == "set" or a.name == "*" for a in n.names)
        or isinstance(n, ast.ExceptHandler) and n.name == "set"
        for n in ast.walk(tree))
    # the builtins that read a set's items without showing their order or the set's text
    item_readers = ("sorted", "len", "sum", "min", "max", "any", "all")

    def spelled(node: ast.AST) -> Optional[str]:
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        return _annotation_for_type(facts.types, type_id) if type_id is not None else None

    def items_only(user: ast.AST, part: ast.AST) -> bool:
        """Whether `user` reads only the items of the set `part`. A lowered set is a V array,
        whose order and text are not the set's, so it may stand for the set only here."""
        if isinstance(user, ast.Call):
            return (isinstance(user.func, ast.Name) and user.func.id in item_readers
                    and getattr(user.func, "_binding", None) is None
                    and len(user.args) == 1 and user.args[0] is part and not user.keywords)
        return (isinstance(user, ast.Compare) and len(user.ops) == 1
                and isinstance(user.ops[0], (ast.In, ast.NotIn)) and user.comparators[0] is part)

    def mark_item_sets(fn: ast.FunctionDef, given: List[ast.stmt], taken: Dict[str, int]) -> None:
        """Mark the set comprehensions of `fn` that may be lowered: the only argument of one
        of `item_readers`, the right side of `in`, or the value of a local name that is
        assigned once and read nowhere else."""
        uses = [(user, part) for user in ast.walk(fn) for part in ast.iter_child_nodes(user)]
        shown = {part.id for user, part in uses if isinstance(part, ast.Name)
                 and isinstance(part.ctx, ast.Load) and not items_only(user, part)}
        for user, part in uses:
            if isinstance(part, ast.SetComp) and items_only(user, part):
                part._items_only = True
        for stmt in given:
            targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
            if (len(targets) == 1 and isinstance(targets[0], ast.Name)
                    and taken.get(targets[0].id) == 1 and targets[0].id not in shown):
                stmt.value._items_only = True

    def wanted(node: ast.AST, allow_walrus: bool = False) -> bool:
        if not isinstance(node, (ast.ListComp, ast.GeneratorExp, ast.DictComp, ast.SetComp)):
            return False
        if any(g.is_async for g in node.generators):
            return False
        item = spelled(node.elt) if isinstance(node, ast.SetComp) else None
        # a V array tells its items apart by value, as a set does for these scalars
        if isinstance(node, ast.SetComp) and (
                set_hidden or not getattr(node, "_items_only", False)
                or item not in ("int", "float", "str", "bool")):
            return False
        if item in ("int", "float"):
            # V declares what the annotations say, and a float annotation also admits an int,
            # which an array of f64 would print as a float: the loop is written only where
            # the items are of the declared type, and are floats on the evidence of every value
            kinds = [facts.types[type_id]["k"] if type_id is not None else None for type_id in
                     (getattr(node.elt, mark, None) for mark in ("_represented", "_type"))]
            if kinds[0] not in (None, item) or item == "float" and kinds[1] != "float":
                return False
        unpacks = any(isinstance(g.target, (ast.Tuple, ast.List)) for g in node.generators)
        # a translated itertools call is a V iterator, which only a loop can read
        iterators = any(getattr(g.iter, "_api", "").startswith(itertools_calls.API)
                        for g in node.generators)
        if not unpacks and not iterators and len(node.generators) == 1 and not allow_walrus:
            return False
        for g in node.generators:
            names = [g.target] if isinstance(g.target, ast.Name) else list(getattr(g.target, "elts", []))
            if not names or not all(isinstance(n, ast.Name) for n in names):
                return False
        if any(isinstance(n, (ast.Await, ast.Yield, ast.YieldFrom, ast.Lambda))
               or isinstance(n, ast.NamedExpr) and not allow_walrus
               for n in ast.walk(node)):
            return False
        if isinstance(node, ast.DictComp):
            return spelled(node.key) in ("str", "int") and spelled(node.value) is not None
        return spelled(node.elt) is not None

    def leading_assignment(expr: ast.expr) -> Optional[ast.NamedExpr]:
        while isinstance(expr, (ast.Compare, ast.BinOp)):
            expr = expr.left
        return expr if isinstance(expr, ast.NamedExpr) else None

    def builtin_range(expr: ast.expr) -> bool:
        return (isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name)
                and expr.func.id == "range" and getattr(expr.func, "_binding", None) is None)

    def local_walrus_return(node: Optional[ast.AST], taken: Dict[str, int]) -> bool:
        if not isinstance(node, ast.ListComp):
            return False
        parts = list(ast.walk(node))
        assignments = [n for n in parts if isinstance(n, ast.NamedExpr)]
        if len(assignments) != 1:
            return False
        assignment = assignments[0]
        target = assignment.target
        binding = getattr(target, "_binding", None)
        if (not isinstance(target, ast.Name) or target.id in taken or binding is None
                or not wanted(node, allow_walrus=True)):
            return False
        prefix = []
        for gen in node.generators:
            prefix.append(gen.iter)
            for test in gen.ifs:
                if leading_assignment(test) is assignment:
                    break
                prefix.append(test)
            else:
                continue
            break
        else:
            return False
        if any(builtin_range(gen.iter) and (
                len(gen.iter.args) not in (1, 2) or gen.iter.keywords
                or any(spelled(arg) != "int" for arg in gen.iter.args))
                for gen in node.generators):
            return False
        prefix.append(assignment.value)

        def uses_binding(part: ast.AST) -> bool:
            return isinstance(part, ast.Name) and getattr(part, "_binding", None) == binding

        if any(uses_binding(part) for expr in prefix for part in ast.walk(expr)):
            return False
        # A fresh binding confined to this comprehension needs no write-back
        # after the generated loop. The assignment runs first in its filter.
        part_ids = {id(part) for part in parts}
        return all(id(part) in part_ids for part in ast.walk(tree) if uses_binding(part))

    def simple(node: ast.AST) -> bool:
        while isinstance(node, ast.Attribute):
            node = node.value
        return isinstance(node, (ast.Name, ast.Constant))

    def first_match(node: ast.AST) -> bool:
        """`next((x for x in xs if test), default)`: the first match, or the default."""
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "next" and getattr(node.func, "_binding", None) is None
                and len(node.args) == 2 and not node.keywords
                and isinstance(node.args[0], ast.GeneratorExp)):
            return False
        gen, default = node.args
        if len(gen.generators) != 1 or gen.generators[0].is_async or not simple(default):
            return False
        target = gen.generators[0].target
        names = [target] if isinstance(target, ast.Name) else list(getattr(target, "elts", []))
        if not names or not all(isinstance(n, ast.Name) for n in names):
            return False
        if any(isinstance(n, (ast.NamedExpr, ast.Await, ast.Yield, ast.YieldFrom, ast.Lambda))
               for n in ast.walk(gen)):
            return False
        text = spelled(gen.elt)
        nothing = isinstance(default, ast.Constant) and default.value is None
        return text is not None and (nothing or spelled(default) == text)

    def generators(node: ast.AST) -> List[ast.comprehension]:
        return node.args[0].generators if isinstance(node, ast.Call) else node.generators

    def find(node: ast.AST, found: List[ast.AST]) -> bool:
        """Collect the comprehensions of an expression that are safe to run first, in the
        order Python reaches them. False once something else would have run before."""
        if wanted(node) or first_match(node):
            found.append(node)
            return True
        if simple(node):
            return True
        parts: List[ast.AST] = []
        if isinstance(node, ast.Call) and not any(k.arg is None for k in node.keywords):
            func = node.func
            if isinstance(func, ast.Attribute):
                parts.append(func.value)
            elif not isinstance(func, ast.Name):
                return False
            parts += node.args + [k.value for k in node.keywords]
        elif isinstance(node, ast.UnaryOp):
            parts = [node.operand]
        elif isinstance(node, ast.BinOp):
            parts = [node.left, node.right]
        elif isinstance(node, ast.Compare):
            parts = [node.left] + node.comparators
        elif isinstance(node, ast.Subscript) and not isinstance(node.slice, ast.Slice):
            parts = [node.value, node.slice]
        elif isinstance(node, ast.Starred):
            parts = [node.value]
        elif isinstance(node, (ast.Tuple, ast.List, ast.Set)):
            parts = list(node.elts)
        elif isinstance(node, ast.Dict) and any(wanted(n) for n in ast.walk(node)
                                                 if isinstance(n, ast.SetComp)):
            for key, value in zip(node.keys, node.values):
                if key is not None:
                    parts.append(key)
                parts.append(value)
        elif isinstance(node, ast.JoinedStr) and any(wanted(n) for n in ast.walk(node)
                                                 if isinstance(n, ast.SetComp)):
            parts = list(node.values)
        elif isinstance(node, ast.FormattedValue) and any(wanted(n) for n in ast.walk(node)
                                                 if isinstance(n, ast.SetComp)):
            parts = [node.value]
            if node.format_spec is not None:
                parts.append(node.format_spec)
        elif isinstance(node, ast.BoolOp):
            find(node.values[0], found)
            return False
        elif isinstance(node, ast.IfExp):
            find(node.test, found)
            return False
        else:
            return False
        for part in parts:
            if not find(part, found):
                return False
        # the call, operation or display itself runs after its parts: nothing later in
        # the statement may be moved in front of it
        return False if isinstance(node, (ast.Call, ast.Subscript, ast.BinOp, ast.Compare)) \
            and not found else not isinstance(node, ast.Call)

    def loop(comp: ast.AST, name: str, target: Optional[ast.Name] = None) -> List[ast.stmt]:
        def load() -> ast.Name:
            return ast.Name(id=name, ctx=ast.Load())

        if isinstance(comp, ast.Call):
            gen, default = comp.args
            text = spelled(gen.elt)
            if isinstance(default, ast.Constant) and default.value is None:
                text = f"Optional[{text}]"
            only = gen.generators[0]
            found_it: List[ast.stmt] = [ast.Assign(targets=[ast.Name(id=name, ctx=ast.Store())],
                                                   value=gen.elt), ast.Break()]
            if only.ifs:
                test = only.ifs[0] if len(only.ifs) == 1 else ast.BoolOp(op=ast.And(),
                                                                         values=list(only.ifs))
                found_it = [ast.If(test=test, body=found_it, orelse=[])]
            search = ast.For(target=only.target, iter=only.iter, body=found_it, orelse=[])
            declaration = ast.AnnAssign(target=target or ast.Name(id=name, ctx=ast.Store()),
                                        annotation=_annotation_node(text, comp), value=default,
                                        simple=1)
            made = [declaration, search]
            for stmt in made:
                for part in ast.walk(stmt):
                    if not hasattr(part, "lineno"):
                        ast.copy_location(part, comp)
            return made
        if isinstance(comp, ast.DictComp):
            text = f"dict[{spelled(comp.key)}, {spelled(comp.value)}]"
            empty: ast.expr = ast.Dict(keys=[], values=[])
            store = ast.Assign(targets=[ast.Subscript(value=load(), slice=comp.key,
                                                      ctx=ast.Store())], value=comp.value)
        else:
            text = f"list[{spelled(comp.elt)}]"
            empty = ast.List(elts=[], ctx=ast.Load())
            store = ast.Expr(value=ast.Call(func=ast.Attribute(value=load(), attr="append",
                                                               ctx=ast.Load()),
                                            args=[comp.elt], keywords=[]))
        body: List[ast.stmt] = [store]
        walrus_filters = any(leading_assignment(test) is not None
                             for gen in comp.generators for test in gen.ifs)
        for g in reversed(comp.generators):
            if walrus_filters and builtin_range(g.iter):
                g.iter._api = "__py2v__.native_range_loop"
            if g.ifs:
                if any(leading_assignment(test) is not None for test in g.ifs):
                    for test in reversed(g.ifs):
                        assignment = leading_assignment(test)
                        before = []
                        if assignment is not None:
                            before.append(ast.Assign(targets=[assignment.target],
                                                     value=assignment.value))
                            test = Replace({id(assignment): assignment.target.id}).visit(test)
                        body = before + [ast.If(test=test, body=body, orelse=[])]
                else:
                    test = g.ifs[0] if len(g.ifs) == 1 else ast.BoolOp(op=ast.And(), values=list(g.ifs))
                    body = [ast.If(test=test, body=body, orelse=[])]
            body = [ast.For(target=g.target, iter=g.iter, body=body, orelse=[])]
        declaration = ast.AnnAssign(target=target or ast.Name(id=name, ctx=ast.Store()),
                                    annotation=_annotation_node(text, comp), value=empty, simple=1)
        made = [declaration] + body
        for stmt in made:
            for part in ast.walk(stmt):
                if not hasattr(part, "lineno"):
                    ast.copy_location(part, comp)
        return made

    def headers(stmt: ast.stmt) -> List[ast.expr]:
        if isinstance(stmt, (ast.Assign, ast.AugAssign, ast.Expr, ast.Return)):
            return [stmt.value] if stmt.value is not None else []
        if isinstance(stmt, ast.AnnAssign):
            return [stmt.value] if stmt.value is not None else []
        if isinstance(stmt, ast.If):
            return [stmt.test]
        if isinstance(stmt, ast.For):
            return [stmt.iter]
        return []

    class Replace(ast.NodeTransformer):
        def __init__(self, names: Dict[int, str]) -> None:
            self.names = names

        def visit(self, node: ast.AST) -> ast.AST:
            if id(node) in self.names:
                name = ast.copy_location(ast.Name(id=self.names[id(node)], ctx=ast.Load()), node)
                for mark in ("_type", "_assumed"):
                    if hasattr(node, mark):
                        setattr(name, mark, getattr(node, mark))
                if isinstance(node, (ast.ListComp, ast.GeneratorExp)) and spelled(node.elt) == "float":
                    name._runtime_annotation = "py2v_float_comprehension"
                if isinstance(node, ast.SetComp):
                    # the loop collected a list; a set comprehension is its distinct items
                    call = ast.copy_location(ast.Call(func=ast.Name(id="set", ctx=ast.Load()),
                                                      args=[name], keywords=[]), node)
                    for mark in ("_type", "_assumed"):
                        if hasattr(node, mark):
                            setattr(call, mark, getattr(node, mark))
                    # A V float array cannot distinguish two fresh NaN objects from
                    # repeated references to one NaN object, as Python sets can.
                    if spelled(node.elt) == "float" and not isinstance(
                            node.elt, (ast.BinOp, ast.Constant)):
                        call._api = "__py2v__.unsupported_float_set_identity"
                    return call
                return name
            return self.generic_visit(node)

    def rewrite(stmts: List[ast.stmt], taken: Dict[str, int]) -> None:
        index = 0
        while index < len(stmts):
            stmt = stmts[index]
            for field in ("body", "orelse", "finalbody"):
                inner = getattr(stmt, field, None)
                if isinstance(inner, list) and inner and isinstance(inner[0], ast.stmt) \
                        and not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    rewrite(inner, taken)
            for handler in getattr(stmt, "handlers", []):
                rewrite(handler.body, taken)
            for case in getattr(stmt, "cases", []):
                rewrite(case.body, taken)
            found: List[ast.AST] = []
            if isinstance(stmt, ast.Return) and local_walrus_return(stmt.value, taken):
                found.append(stmt.value)
            else:
                for expr in headers(stmt):
                    find(expr, found)
            found = [c for c in found if not any(
                isinstance(n, ast.Name) and n.id in taken
                for g in generators(c) for n in ast.walk(g.target))]
            if not found:
                index += 1
                continue
            if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Name) and found == [stmt.value]
                    and not isinstance(stmt.value, ast.SetComp)
                    and taken.get(stmt.targets[0].id) == 1
                    and not any(isinstance(n, ast.Name) and n.id == stmt.targets[0].id
                                for n in ast.walk(stmt.value))):
                # the name is given the comprehension and nothing else: the loop fills it
                made = loop(stmt.value, stmt.targets[0].id, stmt.targets[0])
                stmts[index:index + 1] = made
                index += len(made)
                continue
            names: Dict[int, str] = {}
            before: List[ast.stmt] = []
            for comp in found:
                counter[0] += 1
                name = f"py2v_{'first' if isinstance(comp, ast.Call) else 'comp'}{counter[0]}"
                if isinstance(comp, ast.SetComp):
                    while name in reserved_names:
                        counter[0] += 1
                        name = f"py2v_comp{counter[0]}"
                names[id(comp)] = name
                reserved_names.add(name)
                for user in ast.walk(stmt):
                    if (isinstance(comp, ast.SetComp) and isinstance(user, ast.Compare)
                            and len(user.ops) == 1
                            and isinstance(user.ops[0], (ast.In, ast.NotIn))
                            and user.comparators[0] is comp
                            and not isinstance(user.left, ast.Constant)):
                        original_left = user.left
                        counter[0] += 1
                        left_name = f"py2v_left{counter[0]}"
                        while left_name in reserved_names:
                            counter[0] += 1
                            left_name = f"py2v_left{counter[0]}"
                        reserved_names.add(left_name)
                        saved = ast.copy_location(ast.Assign(
                            targets=[ast.Name(id=left_name, ctx=ast.Store())],
                            value=original_left), original_left)
                        for part in ast.walk(saved):
                            if not hasattr(part, "lineno"):
                                ast.copy_location(part, original_left)
                        before.append(saved)
                        user.left = ast.copy_location(ast.Name(
                            id=left_name, ctx=ast.Load()), original_left)
                        break
                before += loop(comp, name)
            for field, value in ast.iter_fields(stmt):
                if isinstance(value, ast.expr):
                    setattr(stmt, field, Replace(names).visit(value))
            stmts[index:index] = before
            index += len(before) + 1

    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef):
            continue
        # every name the function itself binds: a loop name equal to one would change it
        taken = {a.arg: 1 for a in ast.walk(fn.args) if isinstance(a, ast.arg)}
        given: List[ast.stmt] = []
        pending = list(fn.body)
        while pending:
            node = pending.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda,
                                 ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    taken[node.name] = taken.get(node.name, 0) + 2
                continue
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                taken[node.id] = taken.get(node.id, 0) + 1
            elif isinstance(node, (ast.Global, ast.Nonlocal)):
                for name in node.names:
                    taken[name] = taken.get(name, 0) + 2
            elif (isinstance(node, (ast.Assign, ast.AnnAssign))
                  and isinstance(node.value, ast.SetComp)):
                given.append(node)
            pending.extend(ast.iter_child_nodes(node))
        mark_item_sets(fn, given, taken)
        rewrite(fn.body, taken)


@dataclass
class _AssignmentFlow:
    """Assignments on normal, break, and continue exits of a statement block."""
    normal: Optional[Set[int]]
    breaks: List[Set[int]] = field(default_factory=list)
    continues: List[Set[int]] = field(default_factory=list)


def _definitely_assigned_loads(fn: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> Set[int]:
    """Return identities of eager loads assigned on every incoming normal path.

    This is deliberately conservative: calls may raise before any assignment in a
    try body, a with statement may suppress an exception, and deferred scopes do
    not run when they are defined. Expression-side assignments are not credited.
    """
    safe: Set[int] = set()
    unsafe: Set[int] = set()

    def expression(node: ast.AST, assigned: Set[int]) -> None:
        if isinstance(node, (ast.Lambda, ast.GeneratorExp)):
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            (safe if getattr(node, "_binding", None) in assigned else unsafe).add(id(node))
        for child in ast.iter_child_nodes(node):
            expression(child, assigned)

    def targets(node: ast.AST) -> Set[int]:
        return {part._binding for part in ast.walk(node)
                if isinstance(part, ast.Name) and isinstance(part.ctx, ast.Store)
                and hasattr(part, "_binding")}

    def joined(paths: List[Set[int]]) -> Optional[Set[int]]:
        return set.intersection(*paths) if paths else None

    def block(stmts: List[ast.stmt], initial: Set[int]) -> _AssignmentFlow:
        result = _AssignmentFlow(set(initial))
        for stmt in stmts:
            if result.normal is None:
                break
            step = statement(stmt, result.normal)
            result.normal = step.normal
            result.breaks.extend(step.breaks)
            result.continues.extend(step.continues)
        return result

    def statement(stmt: ast.stmt, assigned: Set[int]) -> _AssignmentFlow:
        current = set(assigned)
        if isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            if stmt.value is not None:
                expression(stmt.value, current)
            lhs = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
            for target in lhs:
                expression(target, current)
                if isinstance(stmt, ast.AugAssign) and isinstance(target, ast.Name):
                    (safe if getattr(target, "_binding", None) in current else unsafe).add(id(target))
                if not isinstance(stmt, ast.AnnAssign) or stmt.value is not None:
                    current.update(targets(target))
            return _AssignmentFlow(current)
        if isinstance(stmt, ast.If):
            expression(stmt.test, current)
            yes, no = block(stmt.body, current), block(stmt.orelse, current)
            return _AssignmentFlow(joined([p for p in (yes.normal, no.normal) if p is not None]),
                                   yes.breaks + no.breaks, yes.continues + no.continues)
        if isinstance(stmt, (ast.For, ast.While)):
            certain = False
            body_entry = set(current)
            if isinstance(stmt, ast.For):
                expression(stmt.iter, current)
                expression(stmt.target, current)
                body_entry.update(targets(stmt.target))
                certain = (isinstance(stmt.iter, (ast.List, ast.Tuple)) and bool(stmt.iter.elts)
                           and not any(isinstance(item, ast.Starred) for item in stmt.iter.elts))
            else:
                expression(stmt.test, current)
                certain = isinstance(stmt.test, ast.Constant) and stmt.test.value is True
            body = block(stmt.body, body_entry)
            exhausted = [p for p in [body.normal] + body.continues if p is not None]
            if not certain:
                exhausted.append(current)
            if isinstance(stmt, ast.While) and certain:
                exhausted = []
            end = block(stmt.orelse, joined(exhausted)) if exhausted else _AssignmentFlow(None)
            paths = body.breaks + ([end.normal] if end.normal is not None else [])
            return _AssignmentFlow(joined(paths), end.breaks, end.continues)
        if isinstance(stmt, ast.Try):
            body = block(stmt.body, current)
            normal = block(stmt.orelse, body.normal) if body.normal is not None else _AssignmentFlow(None)
            paths = [normal.normal] if normal.normal is not None else []
            breaks, continues = body.breaks + normal.breaks, body.continues + normal.continues
            for handler in stmt.handlers:
                entry = set(current)
                if handler.type is not None:
                    expression(handler.type, current)
                outcome = block(handler.body, entry)
                paths.extend([outcome.normal] if outcome.normal is not None else [])
                breaks.extend(outcome.breaks)
                continues.extend(outcome.continues)
            if stmt.finalbody:
                # Finally also executes on exceptions and returns before the first write.
                final = block(stmt.finalbody, current)
                if final.normal is None:
                    return final
                paths = [p | final.normal for p in paths]
                breaks.extend(final.breaks)
                continues.extend(final.continues)
            return _AssignmentFlow(joined(paths), breaks, continues)
        if isinstance(stmt, (ast.With, ast.AsyncWith)):
            entry = set(current)
            for item in stmt.items:
                expression(item.context_expr, entry)
                if item.optional_vars is not None:
                    entry.update(targets(item.optional_vars))
            outcome = block(stmt.body, entry)
            return _AssignmentFlow(current, outcome.breaks, outcome.continues)
        if isinstance(stmt, (ast.Return, ast.Raise)):
            expression(stmt, current)
            return _AssignmentFlow(None)
        if isinstance(stmt, ast.Assert) and isinstance(stmt.test, ast.Constant) and stmt.test.value is False:
            expression(stmt, current)
            return _AssignmentFlow(None)
        if isinstance(stmt, ast.Break):
            return _AssignmentFlow(None, [current])
        if isinstance(stmt, ast.Continue):
            return _AssignmentFlow(None, [], [current])
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return _AssignmentFlow(current)
        expression(stmt, current)
        return _AssignmentFlow(current)

    params = {arg._binding for arg in ast.walk(fn.args) if isinstance(arg, ast.arg)
              and hasattr(arg, "_binding")}
    block(fn.body, params)
    # A later loop iteration or delayed exception-name cleanup can invalidate an
    # earlier write. Do not extend lifting for a binding that can be deleted.
    deleted = {getattr(node, "_binding", None) for node in ast.walk(fn)
               if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Del)}
    handler_names = {node.name for node in ast.walk(fn) if isinstance(node, ast.ExceptHandler)}
    invalid = {id(node) for node in ast.walk(fn) if isinstance(node, ast.Name)
               and (getattr(node, "_binding", None) in deleted or node.id in handler_names)}
    return safe - unsafe - invalid


def _declare_block_locals(tree: ast.Module, table: Optional[symbols.SymbolTable],
                          facts: Optional[infer.TypeFacts],
                          dynamic_bindings: Optional[set] = None,
                          runtime_lists: Optional[Set[int]] = None) -> Set[int]:
    """Declare at the top of its function a local that Python first assigns inside a block
    and uses outside it.

    A Python local belongs to the whole function; a V variable belongs to the block that
    declares it. `if c: label = "a"` / `else: label = "b"` / `return label` needs `label`
    declared before the `if`. Where inference knows the local's whole type (int, float,
    str, bool, or a list or dict of those), the function gets `label: str` as a first
    statement, which the backend emits as a declaration with the type's zero value; the
    assignments then assign. A local whose type is not fully known is left as it was.

    With `dynamic_bindings` (the second run, from `_lower_dynamic_values`), the locals among
    them are declared instead, as `name: Any = None`: a value of unknown type.
    A comprehension collecting runtime values can use `list[Any]` when every read
    is definitely assigned; the returned bindings identify those native lists."""
    if table is None or facts is None:
        return set()
    lifted_lists: Set[int] = set()
    known = {b["id"]: b for b in facts.bindings}
    analyzer = tree._infer_raw

    def boxed_text_map(typ: Optional[Dict[str, Any]]) -> bool:
        return (typ is not None and typ["k"] == "dict" and typ["key"]["k"] == "str"
                and typ["value"]["k"] == "dynamic")

    map_returns = {
        fn["binding"] for fn in facts.functions
        if fn["binding"] is not None and fn["ret_declared"] is not None
        and boxed_text_map(infer.structural_type(facts.types, fn["ret_declared"]))
    }

    def native_map_call(value: ast.expr) -> bool:
        if not isinstance(value, ast.Call) or not isinstance(value.func, ast.Name):
            return False
        binding = getattr(value.func, "_binding", None)
        if binding is None or table.bindings[binding].rebound:
            return False
        if binding in map_returns:
            return True
        path = analyzer.qname(value.func) if binding in analyzer.imports else ""
        entry = analyzer.external_entry(path) if path else None
        return (entry is not None and entry["kind"] == "function"
                and boxed_text_map(entry["data"]["ret_declared"]))

    unsigned_fields = {}
    for cls in ast.walk(tree):
        if not isinstance(cls, ast.ClassDef):
            continue
        fields = {name for name, text in _extract_class_declarations(cls).items() if text == "u64"}
        if fields:
            for method in cls.body:
                if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    unsigned_fields[id(method)] = fields

    def value_comprehension(value: ast.expr) -> bool:
        if not isinstance(value, ast.ListComp):
            return False
        element = value.elt
        type_id = getattr(element, "_assumed", getattr(element, "_type", None))
        return (getattr(element, "_dynamic", False)
                or type_id is not None and facts.types[type_id]["k"] == "dynamic")

    compound = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try)
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        fields = unsigned_fields.get(id(fn), set())
        positional = fn.args.posonlyargs + fn.args.args
        receiver = getattr(positional[0], "_binding", None) if positional else None

        def reads_unsigned_field(value: Optional[ast.expr]) -> bool:
            return (isinstance(value, ast.Attribute) and isinstance(value.value, ast.Name)
                    and getattr(value.value, "_binding", None) == receiver and value.attr in fields)

        # each name occurrence of the function's own code, with the blocks around it
        occurrences: Dict[int, List[Tuple[Tuple[int, ...], ast.Name, Optional[ast.stmt]]]] = {}
        eager_occurrences: Dict[int, List[Tuple[Tuple[int, ...], ast.Name, Optional[ast.stmt]]]] = {}

        def walk(node: ast.AST, blocks: Tuple[int, ...], stmt: Optional[ast.stmt],
                 eager: Dict[int, List[Tuple[Tuple[int, ...], ast.Name, Optional[ast.stmt]]]] = eager_occurrences) -> None:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef,
                                 ast.GeneratorExp)):
                return
            if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp)):
                for part in ast.walk(node):
                    if isinstance(part, ast.Name) and isinstance(part.ctx, ast.Load):
                        binding_id = getattr(part, "_binding", None)
                        if binding_id is not None:
                            eager.setdefault(binding_id, []).append((blocks, part, stmt))
                return
            if isinstance(node, ast.Name):
                binding_id = getattr(node, "_binding", None)
                if binding_id is not None:
                    occurrences.setdefault(binding_id, []).append((blocks, node, stmt))
                return
            if isinstance(node, compound) or type(node).__name__ in ("Match", "TryStar"):
                for field, value in ast.iter_fields(node):
                    if isinstance(value, list) and value and isinstance(value[0], (ast.stmt, ast.ExceptHandler)) \
                            or type(value).__name__ == "list" and field in ("cases",):
                        for index, child in enumerate(value):
                            inner = blocks + (hash((id(node), field, index if not isinstance(child, ast.stmt) else -1)),)
                            walk(child, inner, child if isinstance(child, ast.stmt) else stmt)
                    elif isinstance(value, ast.AST):
                        walk(value, blocks, stmt)
                    elif isinstance(value, list):
                        for child in value:
                            if isinstance(child, ast.AST):
                                walk(child, blocks, stmt)
                return
            if isinstance(node, ast.ExceptHandler) or type(node).__name__ == "match_case":
                for child in ast.iter_child_nodes(node):
                    walk(child, blocks, child if isinstance(child, ast.stmt) else stmt)
                return
            for child in ast.iter_child_nodes(node):
                walk(child, blocks, child if isinstance(child, ast.stmt) else stmt)

        for stmt in fn.body:
            walk(stmt, (), stmt)
        proven_loads: Optional[Set[int]] = None
        declarations: List[ast.stmt] = []
        for binding_id, found in occurrences.items():
            binding = table.bindings[binding_id]
            fact = known.get(binding_id)
            if (fact is None or binding.is_param
                    or binding.declared_global or binding.declared_nonlocal
                    or table.scopes[binding.scope].kind != "function"
                    or getattr(table.scopes[binding.scope], "_node", None) is not fn):
                continue
            found.sort(key=lambda o: (o[1].lineno, o[1].col_offset))
            blocks, first, stmt = found[0]
            if not blocks or not isinstance(first.ctx, ast.Store):
                continue
            typed_parse = (dynamic_bindings is None and isinstance(stmt, ast.AnnAssign)
                           and stmt.target is first and isinstance(stmt.annotation, ast.Name)
                           and stmt.annotation.id == "int" and isinstance(stmt.value, ast.Call)
                           and isinstance(stmt.value.func, ast.Name) and stmt.value.func.id == "int"
                           and getattr(stmt.value.func, "_binding", None) is None
                           and not stmt.value.keywords and len(stmt.value.args) == 1
                           and _truth_kind(stmt.value.args[0], facts) == "str")
            if not typed_parse and (fact.get("declared") is not None
                                    or not isinstance(stmt, ast.Assign)
                                    or len(stmt.targets) != 1 or stmt.targets[0] is not first):
                continue  # a loop variable, a `with` name, an unpacking: declared by their own form
            if all(other[:len(blocks)] == blocks for other, _, _ in found):
                eager = eager_occurrences.get(binding_id, [])
                if not any(other[:len(blocks)] != blocks for other, _, _ in eager):
                    continue
                loads = [node for _, node, site in found + eager
                         if isinstance(node.ctx, ast.Load)
                         or isinstance(site, ast.AugAssign) and site.target is node]
                if proven_loads is None:
                    proven_loads = _definitely_assigned_loads(fn)
                if not loads or any(id(node) not in proven_loads for node in loads):
                    continue  # preserve today's output when assignment is not proven
            type_id = fact.get("assumed", fact.get("inferred"))
            text = _annotation_for_type(facts.types, type_id) if type_id is not None else None
            if typed_parse:
                # The guard introduces a V block. Lift only a definitely assigned local.
                if proven_loads is None:
                    proven_loads = _definitely_assigned_loads(fn)
                if any(isinstance(load.ctx, ast.Load) and id(load) not in proven_loads
                       for _, load, _ in found + eager_occurrences.get(binding_id, [])):
                    continue
                text = "int"
            value: Optional[ast.expr] = None
            special_type, default = "", None
            if dynamic_bindings is None and receiver is not None and fields:
                writes = [site for _, node, site in found if isinstance(node.ctx, ast.Store)]
                if all(isinstance(site, ast.Assign) and reads_unsigned_field(site.value)
                       for site in writes):
                    special_type, default = "u64", 0
            if not special_type and text is None and type_id is not None and dynamic_bindings is None:
                entry = facts.types[type_id]
                if entry["k"] == "union" and len(entry["members"]) == 2:
                    kinds = {facts.types[member]["k"] for member in entry["members"]}
                    scalar = kinds - {"none"}
                    if "none" in kinds and scalar and scalar <= {"int", "float", "bool", "str"}:
                        special_type = f"Optional[{scalar.pop()}]"
                elif entry["k"] == "dict" and native_map_call(stmt.value):
                    special_type = "dict[str, Any]"
            if special_type:
                if proven_loads is None:
                    proven_loads = _definitely_assigned_loads(fn)
                loads = [node for _, node, site in found + eager_occurrences.get(binding_id, [])
                         if isinstance(node.ctx, ast.Load)
                         or isinstance(site, ast.AugAssign) and site.target is node]
                if loads and all(id(node) in proven_loads for node in loads):
                    text = special_type
                    if not special_type.startswith("dict["):
                        value = ast.copy_location(ast.Constant(value=default), fn)
            runtime_class = ""
            runtime_list = False
            if text is None and isinstance(stmt.value, ast.ListComp) and not binding.captured:
                writes = [site for _, node, site in found if isinstance(node.ctx, ast.Store)]
                runtime_list = bool(writes) and all(
                    isinstance(site, ast.Assign) and len(site.targets) == 1
                    and (isinstance(site.value, ast.List)
                         or value_comprehension(site.value)
                         or runtime_lists is not None and binding_id in runtime_lists)
                    for site in writes)
                if runtime_list:
                    if proven_loads is None:
                        proven_loads = _definitely_assigned_loads(fn)
                    loads = [node for _, node, _ in found + eager_occurrences.get(binding_id, [])
                             if isinstance(node.ctx, ast.Load)]
                    if not loads or any(id(node) not in proven_loads for node in loads):
                        continue
                    text = "list[Any]"
            if text is None and dynamic_bindings is None:
                # a runtime object, a list of one, or one that may be None
                held = getattr(tree, "_runtime_binding_types", {}).get(binding_id, "")
                parts = [p.strip() for p in held.split("|")]
                inner = parts[0][5:-1] if parts[0].startswith("list[") else parts[0]
                if inner in _runtime_classes() and len(parts) <= 2 and parts[1:] in ([], ["None"]) \
                        and not (parts[0].startswith("list[") and len(parts) == 2):
                    runtime_class = inner
                    text = "list[py2v_class]" if parts[0].startswith("list[") else (
                        "Optional[py2v_class]" if len(parts) == 2 else "py2v_class")
                    if len(parts) == 2:
                        value = ast.copy_location(ast.Constant(value=None), fn)
            if dynamic_bindings is not None and not runtime_list:
                if text is not None or binding_id not in dynamic_bindings:
                    continue  # declared by the first run, or not a value of unknown type
                text = "Any"
                value = _runtime_call("box", [ast.copy_location(ast.Constant(value=None), fn)], fn)
            if text is None:
                continue
            target = ast.Name(id=first.id, ctx=ast.Store())
            target._binding = binding_id
            declaration = ast.AnnAssign(target=target, annotation=_annotation_node(text, fn),
                                        value=value, simple=1)
            for part in ast.walk(declaration.annotation):
                if isinstance(part, ast.Name) and part.id == "py2v_class":
                    part.id = runtime_class.rsplit(".", 1)[-1]
                    part._api = runtime_class
            ast.copy_location(target, fn)
            ast.copy_location(declaration, fn)
            declarations.append(declaration)
            if runtime_list:
                lifted_lists.add(binding_id)
        if declarations:
            at = 1 if (fn.body and isinstance(fn.body[0], ast.Expr)
                       and isinstance(fn.body[0].value, ast.Constant)
                       and isinstance(fn.body[0].value.value, str)) else 0
            fn.body[at:at] = declarations
    return lifted_lists


def _declared_list_returns(tree: ast.Module) -> Dict[int, str]:
    """The names a function returns as they are (`return out`) under its declared `list[T]`.

    Only element types that V cannot fill silently from another Python type (a `float`
    list takes an int literal) and prints, compares and sorts as Python does are used:
    `int`, `str` and lists of one of them. Not `bool`, classes or tuples (a tuple is a V
    fixed-size array, which prints, compares and sorts as a list does not).
    A name returned under two different declarations is left out."""
    found: Dict[int, set] = {}
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.returns is None:
            continue
        text = _unparse_expr(fn.returns)
        head, _, element = text.partition("[")
        words = set(element.translate(str.maketrans("[],", "   ")).split())
        if (head not in ("list", "List") or not element.endswith("]")
                or words not in ({"int"}, {"str"}, {"list", "int"}, {"list", "str"})):
            continue
        pending = list(ast.iter_child_nodes(fn))
        while pending:
            node = pending.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                continue
            if isinstance(node, ast.Return) and isinstance(node.value, ast.Name):
                binding_id = getattr(node.value, "_binding", None)
                if binding_id is not None:
                    found.setdefault(binding_id, set()).add(text)
            pending.extend(ast.iter_child_nodes(node))
    return {b: next(iter(texts)) for b, texts in found.items() if len(texts) == 1}


def _declare_inferred_containers(tree: ast.Module, table: Optional[symbols.SymbolTable],
                                 facts: Optional[infer.TypeFacts]) -> set:
    """Give `x = []` and `x = {}` the element types that the writes to `x` show.

    The first assignment of a name to an empty list or dict becomes the annotated
    assignment `x: list[T] = []` when inference knows the whole type, so the backend
    declares it as it does an annotated one. Nothing else about the name changes.
    A list whose elements are not of one known type is declared `list[Any]`, a list of
    runtime values; the bindings declared so are returned."""
    if facts is None:
        return set()
    inferred = {b["id"]: b for b in facts.bindings}
    field_text = _empty_field_annotations(tree, facts)
    any_lists: set = set()
    returned_as = _declared_list_returns(tree)

    def annotated(stmt: ast.stmt) -> ast.stmt:
        if id(stmt) in field_text:
            annotation = _annotation_node(field_text[id(stmt)], stmt)
            new = ast.AnnAssign(target=stmt.targets[0], annotation=annotation,
                                value=stmt.value, simple=0)
            return ast.copy_location(new, stmt)
        if not (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1
                and isinstance(stmt.targets[0], ast.Name)
                and (_is_empty_container(stmt.value) or isinstance(stmt.value, ast.Dict))):
            return stmt
        target = stmt.targets[0]
        binding_id = getattr(target, "_binding", None)
        fact = inferred.get(binding_id)
        if fact is None or fact.get("declared") is not None:
            return stmt
        known = fact.get("assumed", fact.get("inferred"))
        binding = table.bindings[binding_id]
        first = binding.sites[0]
        if (first[0], first[1]) != (target.lineno, target.col_offset):
            return stmt
        if binding.declared_global or binding.declared_nonlocal:
            return stmt
        text = _annotation_for_type(facts.types, known) if known is not None else None
        if isinstance(stmt.value, ast.Dict) and stmt.value.keys:
            typ = facts.types[known] if known is not None else {}
            if typ.get("k") != "dict" or text is not None:
                return stmt
            key = facts.types[typ["key"]]["k"]
            if key not in ("str", "int"):
                return stmt
            shape = _scalar_tuple_text(facts.types, typ)
            if shape in ("dict_tuple_float", "dict_tuple_str"):
                text = f"dict[{key}, list[{shape.removeprefix('dict_tuple_')}]]"
            else:
                text = f"dict[{key}, Any]"
        if text is None:
            # The elements are not of one known type: runtime values.
            if isinstance(stmt.value, ast.Dict) or (
                    isinstance(stmt.value, ast.Call) and stmt.value.func.id == "dict"):
                return stmt  # the backend declares an empty dict itself
            text = returned_as.get(binding_id, "")
            if not text:
                text = "list[Any]"
                any_lists.add(binding_id)
        annotation = ast.parse(text, mode="eval").body
        new = ast.AnnAssign(target=target, annotation=annotation, value=stmt.value, simple=1)
        ast.copy_location(new, stmt)
        for part in ast.walk(annotation):
            ast.copy_location(part, stmt)
        return new

    for node in ast.walk(tree):
        for field_name in ("body", "orelse", "finalbody"):
            block = getattr(node, field_name, None)
            if isinstance(block, list):
                block[:] = [annotated(s) if isinstance(s, ast.stmt) else s for s in block]
    return any_lists


def _plan_closures(tree, table, facts):
    """Keep nested definitions at their execution site with lexical captures.

    Symbol identities exclude module names, builtins, inner locals, and class types.
    Mutably captured bindings remain mutable in their owning function as well.
    """
    if table is None or facts is None:
        return
    binding_facts = {b["id"]: b for b in facts.bindings}
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        scope_id = getattr(fn, "_scope_id", None)
        if scope_id is None:
            continue
        parent = table.scopes[scope_id].parent
        if parent is None or table.scopes[parent].kind not in ("function", "lambda"):
            continue
        fn._is_nested = True
        ancestors = set()
        while parent is not None:
            if table.scopes[parent].kind in ("function", "lambda"):
                ancestors.add(parent)
            parent = table.scopes[parent].parent
        captures = {}
        # Defaults, decorators, and annotations are evaluated in the enclosing
        # scope at definition time, not by the closure when it is called.
        for statement in fn.body:
            for part in ast.walk(statement):
                if not isinstance(part, ast.Name):
                    continue
                bid = getattr(part, "_binding", None)
                if bid is None:
                    continue
                binding = table.bindings[bid]
                if binding.scope not in ancestors or binding.kind in ("class", "import"):
                    continue
                if bid == getattr(fn, "_binding", None):
                    fn._is_recursive = True
                    continue
                captures[binding.name] = binding
        fn._capture_names = sorted(captures)
        fn._capture_mutable = []
        fn._capture_types = {}
        for name, binding in captures.items():
            info = binding_facts.get(binding.id, {})
            typ = next((info.get(key) for key in ("declared", "assumed", "inferred")
                        if info.get(key) is not None), None)
            if typ is not None:
                fn._capture_types[name] = _annotation_for_type(facts.types, typ) or "Any"
            if binding.rebound and (binding.kind == "function"
                                    or typ is not None and facts.types[typ]["k"] == "callable"):
                fn._capture_refusal = "rebound_function"
            if binding.rebound or binding.declared_nonlocal:
                fn._capture_mutable.append(name)
                owner = table.scopes[binding.scope]._node
                if owner is not None:
                    owner._captured_mutable = sorted(set(
                        getattr(owner, "_captured_mutable", [])) | {name})


def _plan_bound_appends(tree, table, facts):
    """A saved list.append needs a closure, not the call-only << spelling.

    V captures a mutable array binding. It cannot capture a Python list's identity
    across rebinding of that name, so that case must remain an explicit refusal.
    Unknown receivers keep their ordinary bound method, including user classes.
    """
    callees = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}
    if facts is None or table is None:
        return
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Attribute) and node.attr == "append"
                and isinstance(node.ctx, ast.Load) and id(node) not in callees):
            continue
        typ = getattr(node.value, "_type", None)
        if typ is None or facts.types[typ]["k"] != "list":
            continue
        binding_id = getattr(node.value, "_binding", None)
        if (isinstance(node.value, ast.Name) and binding_id is not None
                and not table.bindings[binding_id].rebound):
            node._bound_append = "list"
        else:
            node._bound_append = "receiver_identity"


def _encode_local_identifiers(tree, table):
    """Give locals with incompatible spellings collision-free V names.

    Work on lexical binding identities, not text, so strings and attributes keep
    their Python values. Exported names, parameters, and captured bindings are
    outside this local-only rewrite.
    """
    if table is None:
        return False
    def local_key(name: str) -> str:
        bare = name.lstrip("_")
        return bare + "_" * (len(name) - len(bare))

    scope_names: dict[int, set[str]] = {scope.id: set() for scope in table.scopes}
    for binding in table.bindings:
        name = binding.name
        if binding.is_param:
            name = name.lower()
        scope_names[binding.scope].add(local_key(name))
    for occurrence in table._occurrences:
        if occurrence.role == "load":
            scope = occurrence.scope
            binding = getattr(occurrence.node, "_binding", None)
            owner = table.bindings[binding].scope if binding is not None else 0
            while scope is not None and scope not in (owner, 0):
                scope_names[scope].add(local_key(occurrence.name))
                scope = table.scopes[scope].parent

    read_underscores = {getattr(n, "_binding", None) for n in ast.walk(tree)
                        if isinstance(n, ast.Name) and n.id == "_"
                        and isinstance(n.ctx, ast.Load)}
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    used.update(binding.name for binding in table.bindings)
    renamed = {}
    for binding in table.bindings:
        name = binding.name
        if (table.scopes[binding.scope].kind != "function" or binding.is_param
                or binding.captured or binding.kind in ("class", "function", "import")):
            continue
        # Only rename sites represented by Name nodes. Except and match bind
        # names through string fields.
        if any(how in ("except", "match") for _, _, how in binding.sites):
            continue
        # V treats capitals as type names and a bare underscore as a discard.
        if (name.isascii() and not name.lstrip("_")[:1].isdigit()
                and not any(c.isupper() for c in name) and binding.id not in read_underscores):
            continue
        if name.isascii() and any(c.isupper() for c in name):
            stem = name.lower()
            candidate = stem
            suffix = 2
            visible = []
            scope = binding.scope
            while scope is not None:
                visible.append(scope_names[scope])
                scope = table.scopes[scope].parent
            while (keyword.iskeyword(candidate) or candidate in infer.BUILTINS
                   or candidate in ("pyrt", "err", "v", "sql", "char", "os", "math", "arrays", "strings")
                   or any(local_key(candidate) in names for names in visible)):
                candidate = f"{stem}_{suffix}"
                suffix += 1
            scope_names[binding.scope].add(local_key(candidate))
        else:
            candidate = "py2v_ident_" + "_".join(f"{ord(c):x}" for c in name)
            while candidate in used:
                candidate += "_"
        used.add(candidate)
        renamed[binding.id] = candidate
    if not renamed:
        return False
    by_scope = {}
    for binding in table.bindings:
        if binding.id in renamed:
            by_scope.setdefault(binding.scope, {})[binding.name] = renamed[binding.id]
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and getattr(node, "_binding", None) in renamed:
            node.id = renamed[node._binding]
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            scope = getattr(node, "_scope_id", None)
            names = getattr(node, "_condition_walrus_names", [])
            replacements = by_scope.get(scope, {})
            node._condition_walrus_names = [replacements.get(n, n) for n in names]
    return bool(renamed)


def process_file(file_path: str, project: Optional[ProjectFacts] = None) -> str:
    """Parse, analyze, and return enriched JSON AST."""
    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()
    try:
        return _process_source(source, file_path, project, None)
    except comprehension_targets.Retry as retry:
        return _process_source(source, file_path, project, retry.args[0])


def _process_source(source: str, file_path: str, project: Optional[ProjectFacts],
                    indexed: Optional[Set[Tuple[int, ...]]]) -> str:
    """The enriched JSON AST of `source`. `indexed` holds the comprehensions to give one
    index name (`comprehension_targets`); None on a first pass, which finds them."""
    tree = ast.parse(source, filename=file_path)
    _drop_overwritten_definitions(tree)
    _plan_overload_definitions(tree)
    _refuse_unsupported_format_fields(tree)

    # Mark the walrus `if` tests the transpiler may hoist, before the
    # `__main__` guard becomes a function, so its block counts as module level
    _detect_walrus_hoists(tree)
    # V generic parameters are one capital letter
    _shorten_generic_names(tree)

    # isinstance() on a parameter whose annotation settles the answer
    _mark_isinstance_subjects(tree)

    # Rewrite __main__ guard
    tree = _rewrite_main_guard(tree)
    _plan_condition_walruses(tree)

    _drop_doctest_runs(tree)
    _lower_sys_reads(tree)
    _name_declared_classes(tree, project)
    _lower_dataclass_fields(tree)
    _state_module_name(tree, project.module_name if project is not None else None)

    # Lexical bindings on the final scope structure, then the types the code shows
    if indexed:
        comprehension_targets.rewrite(tree, indexed)
    table = _resolve_bindings(tree)
    if project is None and table is not None and _share_list_defaults(tree, table):
        table = _resolve_bindings(tree)
    if _qualify_class_constant_reads(tree, table):
        table = _resolve_bindings(tree)
    unpacked = comprehension_targets.candidates(tree, table) if indexed is None else set()
    if _lower_class_text(tree, table, standalone=project is None):
        table = _resolve_bindings(tree)
    if _select_target_definitions(tree, table, project):
        table = _resolve_bindings(tree)
    siblings = _sibling_summaries(project)
    selected = _select_module_branch_functions(tree, table, project, siblings)
    qualified = _qualify_guard_classes(tree, table, project, siblings)
    qualified_locals = _qualify_nested_functions(tree, table, project, siblings)
    returned = _return_branch_definitions(tree, table)
    if selected or qualified or qualified_locals or returned:
        table = _resolve_bindings(tree)
    if _inline_local_raises(tree, table):
        table = _resolve_bindings(tree)
    _mark_math_members(tree, table)
    _mark_math_operations(tree, table)
    _mark_length_extremes(tree, table)
    if project is None:
        _mark_numeric_methods(tree)
    _guard_nested_format_errors(tree)
    _unquote_annotations(tree, table)
    if table is not None and _declare_optional_references(tree, table, guess=project is None):
        table = _resolve_bindings(tree)
    comparison_types = {"Any", "pyrt.Value", "int", "bool", "float", "str"} | {
        n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    comparison_declarations = {n: text for n in ast.walk(tree) if isinstance(n, (ast.arg, ast.AnnAssign))
                               and n.annotation and ((text := _unparse_expr(n.annotation)) in comparison_types or text.startswith(("list[", "List[")))}
    if _encode_local_identifiers(tree, table):
        table = _resolve_bindings(tree)
    if table is not None:
        paths = _stable_import_paths(tree, table)
        for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
            for item in cls.bases + [d.func if isinstance(d, ast.Call) else d for d in cls.decorator_list]:
                path = _qualified_import(item, paths)
                if path in ("dataclasses.dataclass", "typing.NamedTuple", "typing.TypedDict",
                            "typing_extensions.TypedDict", "typing_extensions.NamedTuple"):
                    item._api = path if path == "dataclasses.dataclass" else "__py2v__.typing_shape"
        if project is None:
            _fold_sum_after_scalar_setter(tree, table)
        _lower_scalar_aliases(tree, table)
        _lower_unsigned_method_references(tree, table)
        _mark_scheduling_refusals(tree, table, file_path)
        _mark_nominal_enums(tree, table)
        _mark_local_sequence_rebindings(tree, table)
        _drop_mypyc_metadata(tree, table, project)
        _lower_python_version_components(tree, table)
    _mark_dynamic_isinstance_types(tree, table)
    _retain_type_imports(tree, table, project)
    _mark_runtime_api(tree, table)
    _lower_local_dict_methods(tree, table)
    _lower_exit_statements(tree, table)
    _erase_typing_casts(tree, table)
    string_sites.refuse_string_identity(tree, table)
    static_string_values.fold_static_methods(tree, table, project is None)
    string_sites.lower_string_conversions(tree, table)
    string_sites.fold_displayed_string_operations(tree, table)
    string_sites.mark_string_search(tree, table)
    string_sites.mark_string_edits(tree, table)
    string_list_display.lower(tree, table, _runtime_call)
    string_sites.mark_string_character_methods(tree, table)
    _lower_literal_text(tree, table, closed_file=project is None)
    _expand_bool_calls(tree)
    _detect_class_methods(tree, table)
    iterators = itertools_calls.candidates(tree, table)
    facts = _infer_types(tree, table, project)
    while iterators and itertools_calls.confirm(tree, facts, iterators):
        facts = _infer_types(tree, table, project)
    if _lower_colliding_accessors(tree, table, facts):
        table = _resolve_bindings(tree)
        facts = _infer_types(tree, table, project)
    if table is not None and facts is not None:
        _reduce_masked_recurrences(tree, table, facts)
    _plan_closures(tree, table, facts)
    _refuse_unsafe_uppercase_overrides(tree)
    _lower_named_dunder_operations(tree, facts)
    _plan_bound_appends(tree, table, facts)
    _mark_bound_generator_sums(tree)
    if table is not None:
        _mark_float_index_reads(tree, table)
    _loop_comprehensions(tree, facts)
    if iterators and itertools_calls.settle(tree):
        facts = _infer_types(tree, table, project)
    if unpacked and facts is not None and (
            left := comprehension_targets.remaining(tree, unpacked, facts.types)):
        raise comprehension_targets.Retry(left)
    any_lists = _declare_inferred_containers(tree, table, facts)
    any_lists |= _declare_block_locals(tree, table, facts)
    _lower_optional_text_calls(tree, table, facts)
    _choose_boolop_values(tree, facts)
    _state_truth_tests(tree, table, facts)
    _mark_isinstance_inferred(tree, table, facts)
    _drop_unreachable_type_errors(tree)
    _iterate_string_characters(tree, facts)
    _cache_indexed_string_loops(tree, facts)
    if project is None:
        _annotate_parameters_from_calls(tree, table, facts)
    _annotate_returns(tree, facts)
    if project is None:
        _lower_local_tuple_returns(tree, table, facts)
    _lower_frozensets(tree, table)
    original = tree
    source_nodes = list(ast.walk(original))
    for index, node in enumerate(source_nodes):
        node._list_refusal_id = index
    needs_copy = facts is not None and (
        any(item.get('k') == 'list' for item in facts.types)
        or any(isinstance(node, (ast.List, ast.ListComp)) for node in source_nodes))
    while True:
        # The analyses keep AST object identities. Snapshot attributes while
        # preserving every AST node, then restore those same objects on failure.
        memo = {id(node): node for node in source_nodes}
        snapshot = [(node, copy.deepcopy(vars(node), memo)) for node in source_nodes] if needs_copy else []
        tree = original
        try:
            references = list_refs.plan(tree, table, facts, closed_file=project is None)
            # Dynamic lowering adds lifted lists to its input set. Start each retry fresh.
            _lower_dynamic_values(tree, table, facts, any_lists.copy())
            _preserve_untranslated_format_fields(tree)
            _box_mixed_displays(tree, table, facts)
            _parameterize_bare_containers(tree, table, facts)
            _mark_module_constants(tree, table, package=project is not None, facts=facts)
            _refuse_hidden_module_reads(tree, table)
            # Backend comprehension substitution must not rename V's implicit error binding.
            err_bindings = {getattr(target, "_binding", None)
                            for node in ast.walk(tree) if isinstance(node, ast.comprehension)
                            for target in ast.walk(node.target)
                            if isinstance(target, ast.Name) and target.id == "err"}
            err_bindings.discard(None)
            reserved = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            if table is not None:
                reserved.update(binding.name for binding in table.bindings)
                reserved.update(_v_spelling(binding.name) for binding in table.bindings)
            renamed: Dict[int, str] = {}
            number = 0
            for binding in sorted(err_bindings):
                while f"py2v_comp_err_{number}" in reserved:
                    number += 1
                renamed[binding] = f"py2v_comp_err_{number}"
                reserved.add(renamed[binding])
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and getattr(node, "_binding", None) in renamed:
                    node.id = renamed[node._binding]
            _plan_error_propagation(tree, table, standalone=project is None, facts=facts)
            _mark_nested_comprehensions(tree, table, facts)
            _drop_type_checking_blocks(tree, table)
            list_refs.lower(tree, references, _runtime_call)
            break
        except list_refs.UnsupportedListIdentity as error:
            scopes, group_nodes = error.planner.refusal_scopes(error)
            for node, attributes in snapshot:
                vars(node).clear()
                vars(node).update(attributes)
            progressed = False
            for node in source_nodes:
                if node._list_refusal_id in group_nodes and not getattr(node, '_list_group_refused', False):
                    node._list_group_refused = True
                    progressed = True
                name = scopes.get(node._list_refusal_id)
                if name is not None and not getattr(node, '_list_identity_error', ''):
                    reason = str(error).removeprefix('py2v:').strip()
                    node._list_identity_error = f'{name}: {reason}'
                    progressed = True
            if not progressed:
                raise RuntimeError(f'cannot narrow list identity refusal: {error}') from error

    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            if isinstance(child, (ast.Yield, ast.YieldFrom)):
                child._used_as_value = not isinstance(parent, ast.Expr)

    _mark_project_class_references(tree, table, project)
    _mark_tuple_properties(tree, facts)
    _mark_empty_tuple_text(tree, table)
    _plan_tuple_text_formats(tree, facts)
    _mark_tuple_text_results(tree, table, facts)
    _mark_declared_callees(tree, table)
    if table is not None:
        _mark_literal_list_semantics(tree)
        counts = {}
        for event in table._occurrences:
            scope = event.scope
            while scope and event.role != "load" and not getattr(table.scopes[scope]._node, "_main_guard", False):
                counts[scope, event.name] = counts.get((scope, event.name), 0) + 1
                scope = table.scopes[scope].parent
        declarations = {getattr(n.target if isinstance(n, ast.AnnAssign) else n, "_binding", None): text
                        for n in ast.walk(tree) if (text := comparison_declarations.get(n)) and n.annotation and text == _unparse_expr(n.annotation)
                        and (isinstance(n, ast.arg) or n.value is None or _is_empty_container(n.value) or _infer_type_from_value(n.value) == text)}
        for event in table._occurrences:
            node, scope, binding_id = event.node, table.scopes[event.scope], getattr(event.node, "_binding", None)
            if (isinstance(node, ast.Name) and binding_id in range(len(table.bindings)) and (binding := table.bindings[binding_id]).scope == scope.id
                    and ((scope.kind == "function" and event.role == "load" and counts.get((scope.id, event.name)) == 1
                          and all(getattr(arg, "_binding", None) != binding_id for arg in (scope._node.args.vararg, scope._node.args.kwarg)))
                         or (scope.kind == "class" and event.role == "site" and len(binding.sites) == 1))):
                receiver = getattr(scope._node, "_class_name", "") if binding.is_param and event.name == "self" else ""
                if typ := declarations.get(binding.id) or (receiver if receiver and not scope._node.decorator_list else ""):
                    node._api = getattr(node, "_api", "") or "__py2v__.declared:" + typ

    # Detect nesting levels
    _detect_nesting_levels(tree)

    # Track mutability
    ScopeTracker.mutating_methods = _mutating_method_names(tree)
    ScopeTracker.mutating_functions = _mutating_function_params(tree, table)
    tracker = ScopeTracker()
    tracker.visit(tree)
    mutable_vars = tracker.mutable

    # Find redefined targets
    redefined = _find_redefined_targets(tree)

    # Gather module-level variable annotations and function return annotations
    # into a per-file context so there is no cross-file state pollution.
    ctx = AnalysisContext(
        var_annotations=_gather_var_annotations(tree),
        func_ret_annotations=_gather_func_return_annotations(tree),
        slots_by_class=_collect_slots_by_class(tree),
        table=table,
        facts=facts,
    )
    ctx.class_field_types = _class_field_types(tree, ctx.slots_by_class)

    # An integral float literal is unsafe to preserve as native f64 when an
    # ordinary int is later assigned to the same Python binding.
    int_writes = set()
    float_starts = []
    int_returns = set()
    for fn in tree.body:
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            returns = [n.value for n in ast.walk(fn) if isinstance(n, ast.Return)]
            if (fn.name in ctx.func_ret_annotations
                    and ctx.func_ret_annotations[fn.name] == "int"
                    or returns and all(isinstance(v, ast.Constant)
                                       and type(v.value) is int for v in returns)):
                int_returns.add(fn.name)
    for stmt in ast.walk(tree):
        if not isinstance(stmt, ast.Assign) or len(stmt.targets) != 1:
            continue
        target = stmt.targets[0]
        if not isinstance(target, ast.Name):
            continue
        binding = getattr(target, "_binding", None)
        if binding is None:
            continue
        rhs = stmt.value
        if (ctx.scalar_annotation(rhs) == "int"
                or getattr(rhs, "_runtime_annotation", "") == "int"
                or isinstance(rhs, ast.Constant) and type(rhs.value) is int
                or isinstance(rhs, ast.Name) and ctx.var_annotations.get(rhs.id) == "int"
                or isinstance(rhs, ast.Call) and isinstance(rhs.func, ast.Name)
                and rhs.func.id in int_returns):
            int_writes.add(binding)
        if (isinstance(stmt.value, ast.Constant)
                and type(stmt.value.value) is float and stmt.value.value.is_integer()
                and -(1 << 31) <= stmt.value.value < (1 << 31)):
            float_starts.append((binding, stmt.value))
    for binding, literal in float_starts:
        if binding in int_writes:
            literal._integral_float_rebound = True

    result = _node_to_dict(tree, mutable_vars, redefined, ctx)
    return json.dumps(_hoist_deep_nodes(result, _MAX_JSON_DEPTH))


# V's json2 refuses a document whose dynamic values nest more than 256 containers deep. A long
# `a + b + c + ...` or `elif` chain nests one level per term, so a container that would sit deeper
# than this is moved to the top-level list `py2v_deferred` and replaced by `{"py2v_ref": index}`;
# parser.v puts it back after decoding. A document within the limit is written unchanged.
_MAX_JSON_DEPTH = 128


def _hoist_deep_nodes(root, limit):
    deferred = []
    stack = [(root, 1)]
    while stack:
        node, depth = stack.pop()
        children = list(node.items()) if isinstance(node, dict) else list(enumerate(node))
        for key, child in children:
            if isinstance(child, tuple):
                # json writes a tuple as an array: make it one that can be edited in place.
                child = node[key] = list(child)
            if not isinstance(child, (dict, list)):
                continue
            if depth >= limit:
                node[key] = {"py2v_ref": len(deferred)}
                deferred.append(child)
                # A deferred container sits under the root object and the deferred list.
                stack.append((child, 3))
            else:
                stack.append((child, depth + 1))
    if deferred:
        root["py2v_deferred"] = deferred
    return root


def _pattern_to_dict(pattern, mutable_vars, redefined, ctx):
    """Serialize a Python match pattern node to a dict for JSON output."""
    if pattern is None:
        return None
    t = type(pattern).__name__
    result = {"node_type": t}
    if t == "MatchValue":
        result["value"] = _node_to_dict(pattern.value, mutable_vars, redefined, ctx)
    elif t == "MatchSingleton":
        result["value"] = pattern.value  # None, True, or False
    elif t == "MatchOr":
        result["patterns"] = [
            _pattern_to_dict(p, mutable_vars, redefined, ctx) for p in pattern.patterns
        ]
    elif t == "MatchAs":
        result["name"] = pattern.name  # may be None (wildcard)
        if hasattr(pattern, "pattern") and pattern.pattern is not None:
            result["pattern"] = _pattern_to_dict(pattern.pattern, mutable_vars, redefined, ctx)
    elif t == "MatchSequence":
        result["patterns"] = [
            _pattern_to_dict(p, mutable_vars, redefined, ctx) for p in pattern.patterns
        ]
    elif t == "MatchMapping":
        result["keys"] = [
            _node_to_dict(k, mutable_vars, redefined, ctx) for k in pattern.keys
        ]
        result["patterns"] = [
            _pattern_to_dict(p, mutable_vars, redefined, ctx) for p in pattern.patterns
        ]
        result["rest"] = pattern.rest  # may be None
    elif t == "MatchClass":
        result["cls"] = _node_to_dict(pattern.cls, mutable_vars, redefined, ctx)
        result["patterns"] = [
            _pattern_to_dict(p, mutable_vars, redefined, ctx) for p in pattern.patterns
        ]
        result["kwd_attrs"] = list(pattern.kwd_attrs)
        result["kwd_patterns"] = [
            _pattern_to_dict(p, mutable_vars, redefined, ctx) for p in pattern.kwd_patterns
        ]
    elif t == "MatchStar":
        result["name"] = pattern.name  # may be None (discard)
    return result


def _match_case_to_dict(case, mutable_vars, redefined, ctx):
    """Serialize a match_case node."""
    result = {
        "node_type": "match_case",
        "pattern": _pattern_to_dict(case.pattern, mutable_vars, redefined, ctx),
        "body": [_node_to_dict(s, mutable_vars, redefined, ctx) for s in case.body],
    }
    if case.guard is not None:
        result["guard"] = _node_to_dict(case.guard, mutable_vars, redefined, ctx)
    return result


def main():
    usage = ("Usage: python frontend/ast_dump.py <source.py> [--externals SUMMARIES.json "
             "--root ROOT]\n       python frontend/ast_dump.py --summaries ROOT OUT.json")
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == "--summaries":
        write_summaries(args[1], args[2])
        return
    if not (len(args) == 1 or (len(args) == 5 and args[1] == "--externals"
                               and args[3] == "--root")):
        print(usage, file=sys.stderr)
        sys.exit(1)

    file_path = args[0]
    if not os.path.isfile(file_path):
        print(f"Error: File '{file_path}' does not exist.", file=sys.stderr)
        sys.exit(1)

    project = None
    if len(args) == 5:
        try:
            project = _load_project_facts(args[2], args[4], file_path)
        except Exception as exc:
            print(f"py2v: project facts not read: {type(exc).__name__}: {exc}", file=sys.stderr)

    try:
        print(process_file(file_path, project))
    except SyntaxError as e:
        print(f"SyntaxError in '{file_path}': {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
