"""Identify small strings supplied by a direct binding or a closed-file call."""

import ast
import re
from string import Formatter

from string_sites import binding, builtin


def fold_static_methods(tree, table, closed_file):
    """Retain control flow and dynamic reads while folding pure string operations."""
    if table is None or table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    def identity_comparison(node):
        if not isinstance(node, ast.Compare):
            return False
        operands = [node.left, *node.comparators]
        return any(isinstance(op, (ast.Is, ast.IsNot)) and not any(
            isinstance(value, ast.Constant) and value.value is None for value in (left, right))
            for op, left, right in zip(node.ops, operands, operands[1:]))

    if any(identity_comparison(node) for node in nodes):
        return
    parents = {child: parent for parent in nodes for child in ast.iter_child_nodes(parent)}
    scopes = (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
              ast.Lambda, ast.comprehension)
    unsupported_reflection = {"id", "locals", "globals", "vars", "eval", "exec"}
    if any(isinstance(node, ast.Name) and node.id in unsupported_reflection
           and binding(node) is None for node in nodes):
        return

    def owner(node):
        while node is not None and not isinstance(node, scopes):
            node = parents.get(node)
        return node

    sites = {item.id: item for item in table.bindings
             if not item.captured and not item.declared_global and not item.declared_nonlocal}
    funcs = {binding(node): node for node in tree.body if isinstance(node, ast.FunctionDef)
             and not node.decorator_list and binding(node) in sites
             and len(sites[binding(node)].sites) == 1}
    direct = {}
    reads = {}
    for node in nodes:
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            reads.setdefault(binding(node), []).append(node)
        if not isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for stmt in node.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                target = stmt.targets[0]
            elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
                target = stmt.target
            else:
                continue
            key = binding(target)
            if isinstance(target, ast.Name) and key in sites:
                direct.setdefault(key, []).append((node, stmt.value))

    def assignment(key, read):
        values = direct.get(key, ())
        if not values or len(values) != len(sites[key].sites):
            return None
        scope = owner(read)
        previous = [value for block, value in values if block is scope and value.lineno < read.lineno]
        return previous[-1] if previous else None

    parameters = {}
    if closed_file:
        for function in tree.body:
            if not isinstance(function, ast.FunctionDef) or function.decorator_list:
                continue
            key = binding(function)
            if key not in sites or len(sites[key].sites) != 1:
                continue
            args = function.args
            if args.vararg is not None or args.kwarg is not None or args.kwonlyargs:
                continue
            formals = args.posonlyargs + args.args
            calls = [parents.get(node) for node in reads.get(key, ())]
            if not calls or not all(isinstance(call, ast.Call) and call.func is node
                                    and len(call.args) == len(formals) and not call.keywords
                                    for node, call in zip(reads[key], calls)):
                continue
            for i, formal in enumerate(formals):
                formal_key = binding(formal)
                if (not builtin(formal.annotation, "str") or formal_key not in sites
                        or len(sites[formal_key].sites) != 1):
                    continue
                values = [call.args[i] for call in calls]
                first = values[0]
                if (isinstance(first, ast.Constant) and type(first.value) is str
                        and all(isinstance(value, ast.Constant) and value.value == first.value
                                for value in values)):
                    parameters[formal_key] = first

    def text(node):
        if isinstance(node, ast.Constant) and type(node.value) is str:
            return node.value
        if isinstance(node, ast.JoinedStr):
            parts = []
            for part in node.values:
                if isinstance(part, ast.FormattedValue) and part.conversion in (-1, ord("s")) and part.format_spec is None:
                    part = part.value
                if not isinstance(part, ast.Constant) or type(part.value) is not str:
                    return None
                parts.append(part.value)
            return "".join(parts)
        if isinstance(node, ast.Name):
            key = binding(node)
            if key in parameters:
                return parameters[key].value
            return text(assignment(key, node))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.args and not node.keywords:
            declaration = funcs.get(binding(node.func))
            if (declaration is not None and declaration.lineno < node.lineno and len(declaration.body) == 1
                    and not (declaration.args.posonlyargs or declaration.args.args or declaration.args.kwonlyargs)
                    and isinstance(declaration.body[0], ast.Return)
                    and isinstance(declaration.body[0].value, ast.Constant)):
                return text(declaration.body[0].value)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            holder = binding(node.value)
            constructor = assignment(holder, node.value)
            if (not isinstance(constructor, ast.Call) or constructor.args or constructor.keywords
                    or not isinstance(constructor.func, ast.Name)
                    or any(not isinstance(parents.get(read), ast.Attribute)
                           or parents[read].attr != node.attr
                           or not isinstance(parents[read].ctx, ast.Load)
                           for read in reads[holder])):
                return None
            cls_key = binding(constructor.func)
            if cls_key not in sites:
                return None
            for cls in tree.body:
                if (not isinstance(cls, ast.ClassDef) or binding(cls) != cls_key
                        or cls.bases or cls.keywords or cls.decorator_list or len(cls.body) != 1):
                    continue
                init = cls.body[0]
                if (not isinstance(init, ast.FunctionDef) or init.name != "__init__"
                        or init.decorator_list or len(init.body) != 1):
                    continue
                stmt = init.body[0]
                if (isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Attribute)
                        and stmt.target.attr == node.attr and isinstance(stmt.target.value, ast.Name)
                        and len(init.args.args) == 1
                        and binding(stmt.target.value) == binding(init.args.args[0])
                        and isinstance(stmt.value, ast.Constant)):
                    return text(stmt.value)
        return None

    methods = {"lower", "upper", "title", "capitalize", "casefold", "swapcase", "istitle", "format"}
    unknown = object()

    def evaluate(recv, method, args, kwargs):
        if len(recv) > 256:
            return unknown
        try:
            if method != "format":
                return getattr(recv, method)()
            for _, field, spec, conversion in Formatter().parse(recv):
                # A spec without nested fields or the locale-dependent n type, and with small
                # widths and precisions, formats here exactly as it would at run time.
                if field is not None and ("{" in spec or spec.endswith("n")
                                          or any(int(run) > 1000 for run in re.findall(r"[0-9]+", spec))
                                          or conversion not in (None, "s", "r", "a")
                                          or not (field == "" or field.isdecimal() or field.isidentifier())):
                    return unknown
            return recv.format(*args, **kwargs)
        except (IndexError, KeyError, TypeError, ValueError):
            return unknown

    def format_argument(node):
        # A literal number has one exact text; no literal is a NaN.
        if (isinstance(node, ast.Constant) and type(node.value) in (bool, int, float)
                and abs(node.value) < 1e256):
            return node.value
        # UTF-8 with default error handling is exact for valid Python scalar text.
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "encode" and not node.args and not node.keywords):
            source = text(node.func.value)
            if source is not None:
                try:
                    return source.encode()
                except UnicodeEncodeError:
                    return None
        return text(node)

    def empty_expansion(kw):
        # A direct, fresh {} stays empty if the only reads expand a copy or ask its size.
        if not closed_file or kw.arg is not None or not isinstance(kw.value, ast.Name):
            return False
        key = binding(kw.value)
        value = assignment(key, kw.value)
        if not isinstance(value, ast.Dict) or value.keys or len(sites[key].sites) != 1:
            return False
        for read in reads[key]:
            parent = parents.get(read)
            if isinstance(parent, ast.keyword) and parent.arg is None:
                continue
            if not (isinstance(parent, ast.Call) and builtin(parent.func, "len")
                    and parent.args == [read] and not parent.keywords):
                return False
        return True

    class Fold(ast.NodeTransformer):
        def visit_Subscript(self, node):
            self.generic_visit(node)
            if isinstance(node.value, ast.JoinedStr) and isinstance(node.slice, ast.Slice):
                value = text(node.value)
                if value is not None:
                    node.value = ast.copy_location(ast.Constant(value=value), node.value)
            return node

        def visit_Call(self, node):
            self.generic_visit(node)
            function = node.func
            if (isinstance(function, ast.Attribute) and function.attr == "join"
                    and isinstance(function.value, ast.Constant) and type(function.value.value) is str):
                node.keywords = [kw for kw in node.keywords if not empty_expansion(kw)]
            if not isinstance(function, ast.Attribute) or function.attr not in methods:
                return node
            method = function.attr
            if method != "format" and (node.args or node.keywords):
                return node
            args = [format_argument(arg) for arg in node.args]
            kwargs = {kw.arg: format_argument(kw.value) for kw in node.keywords}
            if (None in args or None in kwargs or None in kwargs.values()
                    or len(kwargs) != len(node.keywords)
                    or any(isinstance(value, (str, bytes)) and len(value) > 256
                           for value in args + list(kwargs.values()))):
                return node
            receiver = function.value
            if isinstance(receiver, ast.IfExp):
                left, right = text(receiver.body), text(receiver.orelse)
                if left is not None and right is not None:
                    first = evaluate(left, method, args, kwargs)
                    second = evaluate(right, method, args, kwargs)
                    if first is not unknown and second is not unknown:
                        return ast.copy_location(ast.IfExp(test=receiver.test,
                                                 body=ast.Constant(value=first),
                                                 orelse=ast.Constant(value=second)), node)
                return node
            value = text(receiver)
            if value is not None:
                result = evaluate(value, method, args, kwargs)
                if result is not unknown:
                    return ast.copy_location(ast.Constant(value=result), node)
            return node

    Fold().visit(tree)
