"""Render a proven string list only at Python text observers."""

import ast
from string import Formatter

from string_sites import StringSites, binding, builtin, internal_call


def lower(tree, table, runtime_call):
    if table is None or table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    producers = {"split", "rsplit", "splitlines"}
    if not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
               and node.func.attr in producers for node in nodes):
        return
    evidence = StringSites(nodes, table)
    parents = {child: parent for parent in nodes for child in ast.iter_child_nodes(parent)}
    reads = {}
    identities = set()
    for node in nodes:
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            reads.setdefault(binding(node), []).append(node)
        if (isinstance(node, ast.FunctionDef) and not node.decorator_list
                and evidence.stable.get(binding(node)) == 1 and len(node.body) == 1
                and isinstance(node.body[0], ast.Return) and isinstance(node.body[0].value, ast.Name)):
            args = node.args
            if (len(args.posonlyargs + args.args) == 1 and not args.kwonlyargs
                    and args.vararg is None and args.kwarg is None
                    and binding(node.body[0].value) == binding((args.posonlyargs + args.args)[0])):
                identities.add(binding(node))

    def split_result(node):
        return (isinstance(node, ast.Call) and getattr(node, "_api", "") in (
                    "__py2v__.string_edit", "__py2v__.string_split",
                    "__py2v__.native_value_error_string_split")
                and isinstance(node.func, ast.Attribute) and node.func.attr in producers)

    def string_list(node):
        if split_result(node):
            return True
        if isinstance(node, (ast.List, ast.Tuple)):
            return any(string_list(item) for item in node.elts)
        if isinstance(node, ast.Name):
            key = binding(node)
            values = evidence.assignments.get(key, ())
            return evidence.stable.get(key) == 1 and len(values) == 1 and split_result(values[0])
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            return (binding(node.func) in identities and len(node.args) == 1 and not node.keywords
                    and split_result(node.args[0]))
        if (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name)
                and isinstance(node.slice, ast.Constant) and type(node.slice.value) is int):
            key = binding(node.value)
            values = evidence.assignments.get(key, ())
            if evidence.stable.get(key) != 1 or len(values) != 1 or not isinstance(values[0], ast.List):
                return False
            if not all(isinstance(parents.get(read), ast.Subscript)
                       and parents[read].value is read and isinstance(parents[read].ctx, ast.Load)
                       for read in reads[key]):
                return False
            items, index = values[0].elts, node.slice.value
            return -len(items) <= index < len(items) and split_result(items[index])
        return False

    def has_tuple(node):
        return isinstance(node, ast.Tuple) or (
            isinstance(node, ast.List) and any(has_tuple(item) for item in node.elts))

    def render(node):
        # Only a tuple of string lists is assembled here; a V array prints no Python tuple.
        if isinstance(node, ast.Tuple) and node.elts and all(map(string_list, node.elts)):
            result = ast.Constant(value="(")
            for i, item in enumerate(node.elts):
                if i:
                    result = ast.BinOp(left=result, op=ast.Add(), right=ast.Constant(value=", "))
                result = ast.BinOp(left=result, op=ast.Add(), right=render(item))
            tail = ast.Constant(value=",)" if len(node.elts) == 1 else ")")
            return ast.copy_location(ast.BinOp(left=result, op=ast.Add(), right=tail), node)
        if has_tuple(node):
            return internal_call("unsupported_string_list_tuple", [], node)
        return runtime_call("str", [runtime_call("box", [node], node)], node)

    def plain_format(node):
        fn = node.func
        if (not isinstance(fn, ast.Attribute) or fn.attr != "format"
                or not isinstance(fn.value, ast.Constant) or type(fn.value.value) is not str):
            return False
        try:
            fields = [(field, spec, conversion) for _, field, spec, conversion
                      in Formatter().parse(fn.value.value) if field is not None]
        except ValueError:
            return False
        return fields in ([("", "", None)], [("0", "", None)])

    class Display(ast.NodeTransformer):
        def visit_Call(self, node):
            self.generic_visit(node)
            if builtin(node.func, "print"):
                node.args = [render(arg) if string_list(arg) and not split_result(arg) else arg
                             for arg in node.args]
            elif len(node.args) == 1 and not node.keywords and string_list(node.args[0]):
                if plain_format(node):
                    node.args[0] = render(node.args[0])
                elif builtin(node.func, "str") or builtin(node.func, "repr"):
                    return render(node.args[0])
            return node

    Display().visit(tree)
