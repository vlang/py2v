"""Calls of itertools functions that the backend writes as plain V loops.

A call is translated only where it is the itertools function: a name imported from
itertools, or a member of the module imported as itertools, bound nowhere else. A call
yielding tuples is translated only where they cannot be told from the V arrays that
stand for them: it is what a `for` iterates, and the loop target is a tuple of names of
the length the source states, or one name that is only indexed, joined, counted, summed,
sorted or iterated inside the loop. `count` is translated only as the whole iterable of
a `for` statement whose name nothing else assigns.
"""

import ast
import struct
import sys

import string_sites

FUNCTIONS = ("permutations", "combinations", "combinations_with_replacement", "product", "count")
API = "__py2v__.itertools_"
_INDEXED = ("permutations", "combinations_with_replacement")
_READERS = ("sum", "len", "min", "max", "list", "sorted")
_SCALARS = ("int", "float", "str", "bool")
_MAX_INDEX_COUNT = sys.maxsize // struct.calcsize("n")


def _binding(node):
    return getattr(node, "_binding", None)


def _builtin_call(node, name):
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == name and _binding(node.func) is None)


def _literal(node):
    """The value of an int literal, negative or not, or None."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        value = _literal(node.operand)
        return -value if value is not None else None
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    return None


def _natural(node):
    """Whether the node is an int literal that is not negative."""
    value = _literal(node)
    return value is not None and value >= 0


def _size_may_mutate_pool(pool, size):
    """Whether an argument evaluated after the pool may change it before it is copied."""
    if isinstance(pool, (ast.List, ast.Tuple, ast.Constant)):
        return False
    return any(isinstance(n, (ast.Call, ast.Attribute, ast.Subscript, ast.NamedExpr))
               and not (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                        and n.func.id == "len" and _binding(n.func) is None)
               for n in ast.walk(size))


def _range_step_can_raise(pool):
    """Whether a `range` in a pool has a step that may be zero (a catchable ValueError)."""
    return any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "range"
               and _binding(n.func) is None and len(n.args) == 3 and not _literal(n.args[2])
               for n in ast.walk(pool))


def _shape(name, call):
    """The iterables and the integer arguments of a call written as translated, or None."""
    if any(isinstance(arg, ast.Starred) for arg in call.args):
        return None
    if name == "product":
        if len(call.keywords) > 1 or any(kw.arg != "repeat" for kw in call.keywords):
            return None
        return call.args, [kw.value for kw in call.keywords]
    if call.keywords:
        return None
    if name == "count":
        if len(call.args) > 2 or len(call.args) == 2 and _literal(call.args[1]) is None:
            return None
        return [], call.args
    if len(call.args) != 2 and not (name == "permutations" and len(call.args) == 1):
        return None
    return call.args[:1], call.args[1:]


def _arity(name, call):
    """The length of every tuple the call yields, where the source states it."""
    if name == "product":
        repeat = _literal(call.keywords[0].value) if call.keywords else 1
        return None if repeat is None else repeat * len(call.args)
    if len(call.args) == 2:
        return _literal(call.args[1])
    pool = call.args[0]
    if isinstance(pool, ast.List) and not any(isinstance(e, ast.Starred) for e in pool.elts):
        return len(pool.elts)
    if isinstance(pool, ast.Constant) and isinstance(pool.value, str):
        return len(pool.value)
    return None


def _product_later_mutates(call):
    """Whether an argument after a pool that is not a display could change it (a call other than
    `len` or `range`, a field or index read, an assignment expression) before `product` copies it."""
    unstable = False
    for arg in call.args + [kw.value for kw in call.keywords]:
        if unstable and any(isinstance(n, (ast.Call, ast.Attribute, ast.Subscript, ast.NamedExpr))
                            and not (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                                     and n.func.id in ("len", "range") and _binding(n.func) is None)
                            for n in ast.walk(arg)):
            return True
        if arg in call.args and not isinstance(arg, (ast.List, ast.Tuple, ast.Constant)):
            unstable = True
    return False


class _Calls:
    def __init__(self, tree, table):
        self.tree = tree
        self.table = table
        self.parents = {}
        self.loads = {}
        self.loops = {}
        for node in ast.walk(tree):
            for child in ast.iter_child_nodes(node):
                self.parents[id(child)] = node
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                self.loads.setdefault(_binding(node), []).append(node)
            elif isinstance(node, (ast.For, ast.comprehension)) and isinstance(node.target, ast.Name):
                self.loops.setdefault(_binding(node.target), []).append(node)
        clean = {b.id for b in table.bindings if b.kind == "import" and not b.rebound}
        self.names, self.modules = {}, set()
        # Only imports that run before any other module statement: nothing can call the
        # name before it is bound.
        for stmt in tree.body:
            if isinstance(stmt, ast.ImportFrom) and stmt.module == "itertools" and not stmt.level:
                self.names.update((_binding(a), a.name) for a in stmt.names
                                  if a.name in FUNCTIONS and _binding(a) in clean)
            elif isinstance(stmt, ast.Import):
                self.modules.update(_binding(a) for a in stmt.names
                                    if a.name == "itertools" and _binding(a) in clean)
            elif not (isinstance(stmt, ast.ImportFrom) or isinstance(stmt, ast.Expr)
                      and isinstance(stmt.value, ast.Constant)):
                break
        # A module whose members the program replaces is not the library's.
        for node in ast.walk(tree):
            if (isinstance(node, ast.Attribute) and not isinstance(node.ctx, ast.Load)
                    and isinstance(node.value, ast.Name)):
                self.modules.discard(_binding(node.value))

    def callee(self, call):
        func = call.func
        if isinstance(func, ast.Name):
            return self.names.get(_binding(func))
        if (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                and func.attr in FUNCTIONS and _binding(func.value) in self.modules):
            return func.attr
        return None

    def loop(self, call):
        """The `for` statement or comprehension clause whose whole iterable is `call`."""
        parent = self.parents.get(id(call))
        if isinstance(parent, ast.For) and parent.iter is call:
            return parent
        if isinstance(parent, ast.comprehension) and parent.iter is call and not parent.is_async:
            owner = self.parents.get(id(parent))
            if isinstance(owner, (ast.ListComp, ast.SetComp, ast.DictComp)):
                return parent
            # A generator is run to its end only by a reader that takes every item.
            user = self.parents.get(id(owner))
            if (isinstance(user, ast.Call) and len(user.args) == 1 and user.args[0] is owner
                    and not user.keywords and isinstance(user.func, ast.Name)
                    and user.func.id in ("sum", "list", "sorted", "min", "max")
                    and _binding(user.func) is None):
                return parent
        return None

    def owner(self, node):
        while node is not self.tree and not isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            node = self.parents[id(node)]
        return node

    def underscore_escapes(self, loop):
        if not isinstance(loop.target, ast.Name) or loop.target.id != "_":
            return False
        owner = loop
        while owner is not None:
            if isinstance(owner, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return False
            owner = self.parents.get(id(owner))
        inside = {id(n) for stmt in loop.body for n in ast.walk(stmt)}
        binding = _binding(loop.target)
        return any(id(n) not in inside for n in ast.walk(self.tree)
                   if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
                   and _binding(n) == binding)

    def items_only(self, load, arity, name):
        """Whether this read of a loop name sees only the items of the tuple it holds."""
        parent = self.parents.get(id(load))
        if isinstance(parent, ast.Subscript):
            index = _literal(parent.slice)
            return (parent.value is load and isinstance(parent.ctx, ast.Load)
                    and index is not None and arity is not None
                    and -arity <= index < arity)
        if isinstance(parent, (ast.For, ast.comprehension)):
            return parent.iter is load
        if not (isinstance(parent, ast.Call) and len(parent.args) == 1 and parent.args[0] is load
                and not parent.keywords):
            return False
        func = parent.func
        if isinstance(func, ast.Name):
            if name in _INDEXED and _builtin_call(parent, "list"):
                user = self.parents.get(id(parent))
                # V cannot pass a clone expression as a mutable argument. Keep
                # master when the callee could require a mutable argument.
                if isinstance(user, ast.Call) and (
                        not isinstance(user.func, ast.Name) or _binding(user.func) is not None):
                    return False
            return (func.id in _READERS and _binding(func) is None
                    and (func.id not in ("min", "max") or arity is not None and arity > 0))
        return (isinstance(func, ast.Attribute) and func.attr == "join"
                and isinstance(func.value, ast.Constant) and isinstance(func.value.value, str))

    def target_fits(self, name, call, target):
        if isinstance(target, ast.Tuple):
            return (bool(target.elts) and all(isinstance(e, ast.Name) for e in target.elts)
                    and name != "count" and _arity(name, call) == len(target.elts))
        if not isinstance(target, ast.Name):
            return False
        binding = _binding(target)
        if binding is None:
            return False
        sites = self.table.bindings[binding].sites
        if name == "count":
            # The loop counter is the name itself: nothing else may assign it.
            return len(sites) == 1
        # A name read after its loop is declared before it, with a type no tuple has.
        inside = {id(node) for loop in self.loops[binding]
                  for part in (loop.body if isinstance(loop, ast.For) else [self.parents[id(loop)]])
                  for node in ast.walk(part)}
        return (all(how in ("for", "comp_for") for _, _, how in sites)
                and all(id(load) in inside and self.items_only(load, _arity(name, call), name)
                        for load in self.loads.get(binding, [])))


def candidates(tree, table):
    """Set `_itertools` on each call that is translated if its arguments have the types
    `confirm` asks for, and return the binding analysis if there is one."""
    if table is None or any(scope.has_star_import for scope in table.scopes):
        return False
    calls = _Calls(tree, table)
    if not calls.names and not calls.modules:
        return False
    # A negative size raises ValueError, which the V iterator reports by stopping the program:
    # a size that is not a literal is translated only where nothing could catch the error.
    exits = string_sites.uncaught(list(ast.walk(tree)))
    found = False
    for call in ast.walk(tree):
        if not isinstance(call, ast.Call) or getattr(call, "_api", ""):
            continue
        name = calls.callee(call)
        loop = calls.loop(call) if name else None
        shape = _shape(name, call) if loop else None
        if shape is None or not calls.target_fits(name, call, loop.target):
            continue
        pools, sizes = shape
        if name in _INDEXED and sizes:
            # CPython converts r to Py_ssize_t and allocates an array of r Py_ssize_t
            # counters, even when the pool is smaller.
            size = _literal(sizes[0])
            if size is not None and not -sys.maxsize - 1 <= size <= _MAX_INDEX_COUNT:
                continue
        if not exits and any(_range_step_can_raise(pool) for pool in pools):
            continue
        if name == "product":
            if _product_later_mutates(call):
                continue
        elif pools and sizes and _size_may_mutate_pool(pools[0], sizes[0]):
            continue
        if name == "count":
            if not isinstance(loop, ast.For) or calls.underscore_escapes(loop):
                continue
        elif not exits and not all(_natural(size) for size in sizes):
            continue
        call._itertools = name
        found = True
    return calls if found else None


def confirm(tree, facts, calls):
    """Mark each candidate whose iterables hold one kind of scalar and whose counts are
    ints with `_api`, which names the function and that scalar; drop the others. Return
    whether one was dropped."""
    def entry(node):
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        return facts.types[type_id] if facts is not None and type_id is not None else {}

    def element(node):
        found = entry(node)
        kind = found.get("k")
        if kind == "list":
            kind = facts.types[found["elem"]].get("k")
            return kind if kind in _SCALARS else None
        if kind == "instance" and found.get("name") == "range":
            return "int"
        return "str" if kind == "str" else None

    nodes = list(ast.walk(tree))
    # In a scope with unsupported set iteration, a list() pool to permutations
    # can already give master a compilable list-identity stop. Do not expose
    # the set iteration by replacing that stop.
    set_scopes = {calls.owner(n) for n in nodes if isinstance(n, (ast.For, ast.comprehension))
                  and entry(n.iter).get("k") == "set"}
    dropped = False
    for call in nodes:
        name = getattr(call, "_itertools", "")
        if not name:
            continue
        pools, counts = _shape(name, call)
        kinds = {element(pool) for pool in pools}
        if (None in kinds or len(kinds) > 1 or any(entry(n).get("k") != "int" for n in counts)
                or name in _INDEXED and _builtin_call(pools[0], "list")
                and (calls.owner(call) in set_scopes or any(entry(arg).get("k") == "set" for arg in pools[0].args))):
            _drop(call)
            dropped = True
            continue
        call._api = API + name + ":" + (kinds.pop() if kinds else "int")
    return isolate(tree) or dropped


def settle(tree):
    """Drop the marks of calls left in a comprehension that was not written as a loop, and
    return whether there was one."""
    loops = {id(node.iter) for node in ast.walk(tree) if isinstance(node, ast.For)}
    dropped = False
    for call in ast.walk(tree):
        if getattr(call, "_itertools", "") and id(call) not in loops:
            _drop(call)
            dropped = True
    return isolate(tree) or dropped


def _drop(call):
    del call._itertools
    if getattr(call, "_api", "").startswith(API):
        del call._api


def isolate(tree):
    """Drop every mark when a member of the itertools module is reached other than as the
    callee of a marked call, and return whether there was one. The backend writes most
    members it does not translate as an empty array that compiles: a file must not start to
    compile around one because its other itertools calls are translated."""
    modules = {_binding(a) for node in ast.walk(tree) if isinstance(node, ast.Import)
               for a in node.names if a.name == "itertools"} - {None}
    marked = {id(call.func) for call in ast.walk(tree)
              if isinstance(call, ast.Call) and getattr(call, "_api", "").startswith(API)}
    if not any(isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
               and (node.value.id == "itertools" or _binding(node.value) in modules)
               and id(node) not in marked for node in ast.walk(tree)):
        return False
    calls = [call for call in ast.walk(tree) if getattr(call, "_itertools", "")]
    for call in calls:
        _drop(call)
    return bool(calls)
