"""Syntax and declaration evidence for string operations lowered by py2v."""

import ast
import codecs
from string import Formatter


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

    def ascii_text(self, node, visiting=frozenset()):
        if isinstance(node, ast.Constant):
            return type(node.value) is str and node.value.isascii()
        if isinstance(node, ast.Name):
            key = binding(node)
            values = self.assignments.get(key, ())
            return (key not in visiting and bool(values) and self.stable.get(key) == len(values)
                    and all(self.ascii_text(value, visiting | {key}) for value in values))
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return self.ascii_text(node.left, visiting) and self.ascii_text(node.right, visiting)
        if isinstance(node, ast.IfExp):
            return self.ascii_text(node.body, visiting) and self.ascii_text(node.orelse, visiting)
        return False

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


def lower_string_conversions(tree, table):
    if table is None or table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    evidence = StringSites(nodes, table)
    parents = {child: parent for parent in nodes for child in ast.iter_child_nodes(parent)}

    reads = {}
    for node in nodes:
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            reads.setdefault(binding(node), []).append(node)

    def observes_set(read):
        parent = parents.get(read)
        if isinstance(parent, ast.Compare):
            return (parent.comparators == [read] and isinstance(parent.ops[0], (ast.In, ast.NotIn)))
        return (isinstance(parent, ast.Call) and parent.args == [read] and not parent.keywords
                and any(builtin(parent.func, use) for use in ("len", "sorted")))

    def local_set(parent, node):
        if not (isinstance(parent, ast.Assign) and parent.value is node and len(parent.targets) == 1
                and isinstance(parent.targets[0], ast.Name)):
            return False
        key = binding(parent.targets[0])
        return evidence.stable.get(key) == 1 and all(observes_set(read) for read in reads.get(key, ()))

    def lower(node):
        if not node.args or len(node.args) > 2 or not evidence.text(node.args[0]):
            return node
        value = node.args[0]
        parent = parents.get(node)
        name = next((name for name in ("tuple", "set", "reversed", "enumerate")
                     if builtin(node.func, name)), "")
        if not name:
            return node
        iteration = isinstance(parent, (ast.For, ast.comprehension)) and parent.iter is node
        member = (isinstance(parent, ast.Compare) and parent.comparators == [node]
                  and isinstance(parent.ops[0], (ast.In, ast.NotIn)) and evidence.text(parent.left))
        call = isinstance(parent, ast.Call) and parent.args == [node] and not parent.keywords
        if name != "tuple":
            if (name == "reversed" and (iteration or member)
                    or name == "enumerate" and iteration and isinstance(parent.target, (ast.Tuple, ast.List))
                    or name == "set" and (member or local_set(parent, node) or call and any(
                        builtin(parent.func, use) for use in ("len", "sorted")))):
                return node
            return internal_call("unsupported_string_" + name, [], node)
        if len(node.args) != 1 or node.keywords:
            return node
        plain_text_call = (isinstance(parent, ast.Call) and node in parent.args
                           and any(builtin(parent.func, use) for use in ("print", "str", "repr")))
        format_field = (call and isinstance(parent.func, ast.Attribute) and parent.func.attr == "format"
                        and isinstance(parent.func.value, ast.Constant) and parent.func.value.value == "{}")
        enclosing = parents.get(parent)
        percent_field = (isinstance(parent, ast.Tuple) and parent.elts == [node]
                         and isinstance(enclosing, ast.BinOp) and enclosing.right is parent
                         and isinstance(enclosing.op, ast.Mod) and isinstance(enclosing.left, ast.Constant)
                         and enclosing.left.value == "%s")
        if plain_text_call or format_field or percent_field:
            if type(value) is ast.Constant:
                return ast.copy_location(ast.Constant(value=repr(tuple(value.value))), node)
            text = internal_call("string_tuple_text", [value], node)
            text._runtime_annotation = "string"
            return text
        if call and builtin(parent.func, "bool"):
            length = internal_call("text_length", [value], node)
            length._runtime_annotation = "int"
            return ast.copy_location(ast.Compare(left=length, ops=[ast.NotEq()],
                                                  comparators=[ast.Constant(value=0)]), node)
        if iteration or member or call and any(builtin(parent.func, use) for use in ("list", "len")):
            characters = internal_call("text_characters", [value], node)
            characters._runtime_annotation = "[]string"
            return characters
        return internal_call("unsupported_string_tuple", [], node)

    class Lower(ast.NodeTransformer):
        def visit_Compare(self, node):
            operands = [node.left, *node.comparators]
            if (len(node.ops) == 1 and isinstance(node.ops[0], (ast.Eq, ast.NotEq))
                    and all(isinstance(item, ast.Call) and builtin(item.func, "set")
                            and len(item.args) == 1 and not item.keywords
                            and isinstance(item.args[0], (ast.Constant, ast.Name))
                            and evidence.text(item.args[0]) for item in operands)):
                # An ordered list of unique code points is an exact key for equality.
                keys = [internal_call("string_set_key", item.args, item) for item in operands]
                for key in keys:
                    key._runtime_annotation = "[]rune"
                node.left, node.comparators = keys[0], keys[1:]
            return self.generic_visit(node)

        def visit_Call(self, node):
            if any(builtin(node.func, use) for use in ("str", "repr", "bool")) and (
                    len(node.args) == 1 and not node.keywords and isinstance(node.args[0], ast.Call)
                    and builtin(node.args[0].func, "tuple")):
                converted = lower(node.args[0])
                if converted is not node.args[0]:
                    return converted
            self.generic_visit(node)
            return lower(node)

    Lower().visit(tree)


def mark_string_search(tree, table):
    if table is None or table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    evidence = StringSites(nodes, table)
    methods = {"find", "rfind", "index", "rindex", "count", "startswith", "endswith"}
    for node in nodes:
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in methods and not getattr(node, "_api", "")
                and evidence.text(node.func.value)):
            node._api = ("__py2v__.string_search_index"
                         if node.func.attr in {"index", "rindex"} else "__py2v__.string_search")


def fold_displayed_string_operations(tree, table):
    """Fold an exact result only at a text observer of the original object."""
    if table is None or table.scopes[0].has_star_import:
        return

    methods = {
        "capitalize", "casefold", "center", "count", "endswith", "expandtabs", "find",
        "index", "isalnum", "isalpha", "isascii", "isdecimal", "isdigit", "isidentifier",
        "islower", "isnumeric", "isprintable", "isspace", "istitle", "isupper", "join",
        "ljust", "lower", "lstrip", "maketrans", "partition", "removeprefix",
        "removesuffix", "replace", "rfind", "rindex", "rjust", "rpartition",
        "rsplit", "rstrip", "split", "splitlines", "startswith", "strip",
        "swapcase", "title", "translate", "upper", "zfill",
    }
    unseen = object()

    def literal(node):
        try:
            value = ast.literal_eval(node)
        except (TypeError, ValueError, SyntaxError):
            return unseen

        def small(item):
            if type(item) in (str, bytes):
                return len(item) <= 256
            if type(item) is int:
                return abs(item) <= 4096
            if item is None or type(item) is bool:
                return True
            if type(item) in (list, tuple):
                return len(item) <= 16 and all(small(part) for part in item)
            if type(item) is dict:
                return len(item) <= 16 and all(small(key) and small(val) for key, val in item.items())
            return False

        return value if small(value) else unseen

    def exact_call(node):
        if not isinstance(node, ast.Call):
            return unseen
        args = [literal(arg) for arg in node.args]
        keywords = {keyword.arg: literal(keyword.value) for keyword in node.keywords}
        if (any(arg is unseen for arg in args) or None in keywords
                or len(keywords) != len(node.keywords)
                or any(value is unseen for value in keywords.values())):
            return unseen
        callee = node.func
        try:
            if isinstance(callee, ast.Attribute):
                recv = literal(callee.value)
                if type(recv) is str and callee.attr in methods:
                    return getattr(recv, callee.attr)(*args, **keywords)
                if (type(recv) is str and callee.attr == "encode" and not keywords
                        and (not args or args[0] in ("utf-8", "ascii", "latin-1"))
                        and (len(args) < 2 or args[1] in ("strict", "ignore", "replace"))):
                    return recv.encode(*args)
                if (builtin(callee.value, "dict") and callee.attr == "fromkeys"
                        and len(args) == 1 and type(args[0]) is str and not keywords):
                    return dict.fromkeys(args[0])
            if len(args) == 1 and type(args[0]) is str and not keywords:
                for name, convert in (("list", list), ("sorted", sorted)):
                    if builtin(callee, name):
                        return convert(args[0])
        except (IndexError, LookupError, OverflowError, TypeError, ValueError):
            pass
        return unseen

    evidence = StringSites(ast.walk(tree), table)

    def boolean_result(value):
        if isinstance(value, ast.Compare):
            operands = [value.left, *value.comparators]
            return (all(isinstance(op, (ast.In, ast.NotIn, ast.Is, ast.IsNot)) for op in value.ops)
                    or all(evidence.text(operand) for operand in operands))
        if isinstance(value, ast.UnaryOp) and isinstance(value.op, ast.Not):
            return True
        if not isinstance(value, ast.Call):
            return False
        if builtin(value.func, "bool") and len(value.args) <= 1 and not value.keywords:
            return bool(value.args)
        return (isinstance(value.func, ast.Attribute) and evidence.text(value.func.value)
                and value.func.attr in {"startswith", "endswith", "isalnum", "isalpha", "isdigit",
                                       "islower", "isupper", "isspace", "istitle"})

    def plain_format(node):
        callee = node.func
        if (not isinstance(callee, ast.Attribute) or callee.attr != "format"
                or not isinstance(callee.value, ast.Constant) or type(callee.value.value) is not str
                or len(node.args) != 1 or node.keywords or not boolean_result(node.args[0])):
            return False
        try:
            fields = [(field, spec, conversion) for _, field, spec, conversion
                      in Formatter().parse(callee.value.value) if field is not None]
        except ValueError:
            return False
        return fields in ([("", "", None)], [("0", "", None)])

    class Fold(ast.NodeTransformer):
        def visit_Call(self, node):
            self.generic_visit(node)
            if builtin(node.func, "print"):
                for index, arg in enumerate(node.args):
                    value = exact_call(arg)
                    if value is not unseen:
                        node.args[index] = ast.copy_location(ast.Constant(value=str(value)), arg)
            elif plain_format(node):
                value = node.args[0]
                form = ast.IfExp(test=value, body=ast.Constant(value="True"),
                                 orelse=ast.Constant(value="False"))
                node.args[0] = ast.copy_location(form, value)
            elif len(node.args) == 1 and not node.keywords:
                value = exact_call(node.args[0])
                if value is not unseen:
                    for name, display in (("str", str), ("repr", repr)):
                        if builtin(node.func, name):
                            return ast.copy_location(ast.Constant(value=display(value)), node)
            return node

    Fold().visit(tree)


def mark_string_edits(tree, table):
    if table is None or table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    evidence = StringSites(nodes, table)
    methods = {"replace", "split", "rsplit", "splitlines", "expandtabs", "ljust", "rjust"}
    for node in nodes:
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in methods and not getattr(node, "_api", "")
                and evidence.text(node.func.value)):
            node._api = "__py2v__.string_edit"
            sep = node.args[0] if node.args else next(
                (kw.value for kw in node.keywords if kw.arg == "sep"), None)
            if node.func.attr in {"split", "rsplit"} and sep is not None:
                fixed = isinstance(sep, ast.Constant) and (sep.value is None or type(sep.value) is str)
                if not fixed or sep.value == "":
                    # An empty separator raises a ValueError a handler can catch.
                    node._api = "__py2v__.string_split"


def mark_string_encode(node, exits):
    """Choose how `text.encode(...)` is lowered. Master writes `text.bytes()` for every call, which is
    right whenever the codec leaves that text's bytes as UTF-8 does (any codec on some text, UTF-8 on
    all), so a call keeps it unless it is an exact translation: ASCII or Latin-1 under any spelling
    Python accepts, with `ignore`, `replace`, or `strict` where nothing can catch the stop."""
    names = ("encoding", "errors")
    if len(node.args) > 2 or any(isinstance(arg, ast.Starred) for arg in node.args):
        return
    slots = list(zip(names, node.args)) + [(keyword.arg, keyword.value) for keyword in node.keywords]
    values = {}
    for slot, value in slots:
        if slot not in names or slot in values or not (isinstance(value, ast.Constant)
                                                       and type(value.value) is str):
            return
        values[slot] = value
    encoding = values.get("encoding")
    handler = values["errors"].value if "errors" in values else "strict"
    try:
        codec = codecs.lookup(encoding.value).name if encoding else "utf-8"
    except (LookupError, ValueError):
        return
    spelling = {"ascii": "ascii", "iso8859-1": "latin-1"}.get(codec)
    if spelling is None:
        return
    encoding.value = spelling
    if handler in ("ignore", "replace"):
        node._api = "__py2v__.string_character_method"
    elif handler == "strict" and exits:
        node._api = "__py2v__.string_encode_exact"


def uncaught(nodes):
    """Whether nothing in the file can catch an exception or see the program end, so that a
    stop with CPython's error line is what CPython does."""
    catching = (ast.Try, ast.With, ast.AsyncWith) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())
    watched = any((isinstance(node, ast.Import) and any(alias.name == "atexit" for alias in node.names))
                  or (isinstance(node, ast.ImportFrom) and node.module == "atexit")
                  or (isinstance(node, ast.Attribute) and node.attr == "excepthook")
                  for node in nodes)
    return not watched and not any(isinstance(node, catching) for node in nodes)


def mark_string_character_methods(tree, table):
    if table is None or table.scopes[0].has_star_import:
        return
    nodes = list(ast.walk(tree))
    evidence = StringSites(nodes, table)
    # where nothing can catch it or see the program end, a strict encoding may stop with CPython's
    # UnicodeEncodeError line
    exits = uncaught(nodes)
    for node in nodes:
        if (not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute)
                or getattr(node, "_api", "") or not evidence.text(node.func.value)):
            continue
        name = node.func.attr
        if name == "encode":
            mark_string_encode(node, exits)
            continue
        if (not node.args and not node.keywords and name in
                {"capitalize", "upper", "isalnum", "isalpha", "isdigit", "islower", "isupper"}
                and evidence.ascii_text(node.func.value)):
            if name == "capitalize":
                value = node.func.value
                lower = ast.copy_location(ast.Attribute(value=value, attr="lower", ctx=ast.Load()), value)
                node.func.value = ast.copy_location(ast.Call(func=lower, args=[], keywords=[]), value)
            continue
        if (name == "join" and len(node.args) == 1 and not node.keywords
                and evidence.text(node.args[0])
                and (isinstance(node.args[0], ast.Constant) or isinstance(node.func.value, ast.Constant))):
            node._api = "__py2v__.string_join_characters"
        elif name in {"capitalize", "upper", "isalnum", "isalpha", "isdigit", "islower",
                      "isupper", "isspace"}:
            node._api = "__py2v__.string_character_method"
