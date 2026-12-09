"""Syntax and declaration evidence for string operations lowered by py2v."""

import ast


def binding(node):
    return getattr(node, "_binding", None)


def builtin(node, name):
    return isinstance(node, ast.Name) and node.id == name and binding(node) is None


class StringSites:
    def __init__(self, nodes, table):
        nodes = list(nodes)
        self.declarations = set()
        self.assignments = {}
        self.functions = {}
        self.classes = {}
        for node in nodes:
            if isinstance(node, ast.arg) and builtin(node.annotation, "str"):
                self.declarations.add(binding(node))
            elif isinstance(node, ast.FunctionDef) and builtin(node.returns, "str"):
                if not node.decorator_list:
                    self.functions[binding(node)] = node
            elif (isinstance(node, ast.ClassDef) and not node.decorator_list
                  and not node.bases and not node.keywords
                  and not any(isinstance(item, ast.FunctionDef) and (
                      item.decorator_list or item.name in {"__new__", "__getattribute__", "__getattr__", "__setattr__"})
                              for item in node.body)):
                fields = set()
                for stmt in node.body:
                    if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                        if builtin(stmt.annotation, "str"):
                            fields.add(stmt.target.id)
                    if isinstance(stmt, ast.FunctionDef) and stmt.name == "__init__":
                        params = stmt.args.posonlyargs + stmt.args.args
                        if not params:
                            continue
                        for item in stmt.body:
                            if (isinstance(item, ast.AnnAssign) and builtin(item.annotation, "str")
                                    and isinstance(item.target, ast.Attribute)
                                    and isinstance(item.target.value, ast.Name)
                                    and binding(item.target.value) == binding(params[0])):
                                fields.add(item.target.attr)
                self.classes[binding(node)] = fields
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        self.assignments.setdefault(binding(target), []).append(node.value)
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                if node.value is not None:
                    self.assignments.setdefault(binding(node.target), []).append(node.value)
        self.stable = {
            b.id: len(b.sites) for b in table.bindings
            if not b.declared_global and not b.declared_nonlocal
        }

    def alias_origin(self, node, visiting=frozenset()):
        key = binding(node)
        if not isinstance(node, ast.Name) or self.stable.get(key) != 1 or key in visiting:
            return None
        values = self.assignments.get(key, ())
        if len(values) == 1 and isinstance(values[0], ast.Name):
            return self.alias_origin(values[0], visiting | {key})
        return key

    def owner(self, node, visiting):
        key = binding(node)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            owner = binding(node.func)
            if self.stable.get(owner) == 1:
                return owner
        if isinstance(node, ast.Name) and self.stable.get(key) == 1 and key not in visiting:
            values = self.assignments.get(key, ())
            if len(values) == 1:
                return self.owner(values[0], visiting | {key})
        return None

    def text(self, node, visiting=frozenset()):
        if isinstance(node, ast.Constant):
            return type(node.value) is str
        if isinstance(node, ast.JoinedStr):
            return True
        if isinstance(node, ast.Name):
            key = binding(node)
            if key not in self.stable or key in visiting:
                return False
            values = self.assignments.get(key, ())
            return ((values or key in self.declarations)
                    and self.stable[key] == len(values) + (key in self.declarations)
                    and all(self.text(value, visiting | {key}) for value in values))
        if isinstance(node, ast.IfExp):
            return self.text(node.body, visiting) and self.text(node.orelse, visiting)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return self.text(node.left, visiting) and self.text(node.right, visiting)
        if isinstance(node, ast.Attribute):
            return node.attr in self.classes.get(self.owner(node.value, visiting), ())
        if isinstance(node, ast.Subscript):
            return self.text(node.value, visiting)
        if isinstance(node, ast.Call):
            callee = node.func
            if isinstance(callee, ast.Name):
                key = binding(callee)
                return builtin(callee, "str") or key in self.functions and self.stable.get(key) == 1
            return (isinstance(callee, ast.Attribute)
                    and callee.attr in {"join", "strip", "lstrip", "rstrip", "upper", "lower",
                                        "replace", "removeprefix", "removesuffix", "format",
                                        "capitalize", "casefold", "swapcase", "title",
                                        "ljust", "rjust", "center", "zfill", "expandtabs"}
                    and self.text(callee.value, visiting))
        return False


def internal_call(kind, args, like):
    """Build a marked call that does not resolve a user spelling."""
    name = ast.copy_location(ast.Name(id=kind, ctx=ast.Load()), like)
    call = ast.copy_location(ast.Call(func=name, args=args, keywords=[]), like)
    call._api = "__py2v__." + kind
    return call


def refuse_string_identity(tree, table):
    if table is None or table.scopes[0].has_star_import:
        return
    evidence = StringSites(ast.walk(tree), table)

    def folded(node):
        # CPython folds plain literal concatenations into one constant of the module, the
        # object of an equal literal. An f-string operand is not folded.
        if isinstance(node, ast.Constant) and type(node.value) is str:
            return node.value
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            left, right = folded(node.left), folded(node.right)
            if left is not None and right is not None and len(left) + len(right) <= 4096:
                return left + right
        return None

    def source_text(node):
        if isinstance(node, ast.Name):
            key = binding(node)
            values = evidence.assignments.get(key, ())
            return folded(values[0]) if evidence.stable.get(key) == 1 and len(values) == 1 else None
        return literal_object(node)

    def literal_object(node):
        if folded(node) is not None:
            return folded(node)
        if isinstance(node, ast.Subscript):
            index, sign = node.slice, 1
            if isinstance(index, ast.UnaryOp) and isinstance(index.op, ast.USub):
                index, sign = index.operand, -1
            source = source_text(node.value)
            if source is not None and isinstance(index, ast.Constant) and type(index.value) is int:
                i = sign * index.value
                # Indexing returns CPython's cached object for an ASCII character.
                if -len(source) <= i < len(source) and ord(source[i]) < 128:
                    return source[i]
        if isinstance(node, ast.JoinedStr) and len(node.values) == 1:
            item = node.values[0]
            if isinstance(item, ast.FormattedValue) and item.conversion == -1 and item.format_spec is None:
                if isinstance(item.value, ast.Constant) and type(item.value.value) is str:
                    return item.value.value
        return None

    def value(node):
        # Two different values are never one object, wherever either was allocated.
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in {"lower", "upper", "casefold", "capitalize", "swapcase"}
                and not node.args and not node.keywords):
            receiver = value(node.func.value)
            return None if receiver is None else getattr(receiver, node.func.attr)()
        return source_text(node)

    def same_read(left, right):
        if isinstance(left, ast.Attribute) and isinstance(right, ast.Attribute):
            return (left.attr == right.attr and isinstance(left.value, ast.Name)
                    and isinstance(right.value, ast.Name) and binding(left.value) == binding(right.value))
        if isinstance(left, ast.IfExp) and isinstance(right, ast.IfExp):
            test = left.test
            return (isinstance(test, ast.Compare) and isinstance(test.left, ast.Name)
                    and getattr(test.left, "_math_member", "")
                    and all(isinstance(value, ast.Constant) for value in test.comparators)
                    and all(literal_object(value) is not None for value in (left.body, left.orelse))
                    and ast.dump(left) == ast.dump(right))
        return literal_object(left) is not None and literal_object(left) == literal_object(right)

    def empty_join(node):
        if (not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute)
                or node.func.attr != "join" or literal_object(node.func.value) is None
                or len(node.args) != 1 or node.keywords):
            return False
        arg = node.args[0]
        return (isinstance(arg, ast.Call) and builtin(arg.func, "list") and not arg.keywords
                and len(arg.args) == 1 and literal_object(arg.args[0]) == "")

    class Refuse(ast.NodeTransformer):
        def visit_Compare(self, node):
            operands = [node.left, *node.comparators]
            for op, left, right in zip(node.ops, operands, operands[1:]):
                if not isinstance(op, (ast.Is, ast.IsNot)):
                    continue
                if not (evidence.text(left) and evidence.text(right)):
                    continue
                if isinstance(left, ast.Name) and isinstance(right, ast.Name):
                    same = binding(left) == binding(right)
                    origin = evidence.alias_origin(left)
                    if same or origin is not None and origin == evidence.alias_origin(right):
                        continue
                known = value(left), value(right)
                if None not in known and known[0] != known[1]:
                    continue
                if (isinstance(left, ast.Constant) and isinstance(right, ast.Constant)
                        or same_read(left, right)):
                    continue
                if len(node.ops) == 1 and (literal_object(left) == "" and empty_join(right)
                                           or literal_object(right) == "" and empty_join(left)):
                    return ast.copy_location(ast.Constant(value=isinstance(op, ast.Is)), node)
                return internal_call("unsupported_str_identity", [], node)
            return self.generic_visit(node)

    Refuse().visit(tree)
