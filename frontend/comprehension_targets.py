"""Give a comprehension over `enumerate` or `zip` one loop name.

The backend says a comprehension with one `for` as `.filter(...).map(...)`, where `it` is the
one loop name; a tuple of names has none. Where `_loop_comprehensions` does not write the loop
out, the comprehension is said over an index, the same Python program while the lists do not
change:

    sum(d ** (i + 1) for i, d in enumerate(digits))
    sum(digits[k] ** (k + 1) for k in range(len(digits)))

A first pass over a file finds them (`candidates`, then `remaining` after the loops are
written); `Retry` starts the file again, and `rewrite` puts the index in before any analysis.
"""

import ast
import copy

# builtins that cannot change a list while it is read, and give an int, a float or a str
_PURE_CALLS = {"bin", "float", "hex", "int", "len", "max", "min", "oct",
               "round", "str"}
# builtins that read a whole generator before anything else can run
_CONSUMERS = {"sum", "min", "max", "any", "all", "list", "tuple"}
# names the rewrite reads or writes, which must be the builtins
_EMITTED = {"enumerate", "zip", "range", "len", "min", "builtins", "__builtins__"}
# the parts of an element or a filter: nothing that binds a name or opens a scope
_PLAIN = (ast.Constant, ast.Name, ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare,
          ast.Subscript, ast.Slice, ast.Attribute, ast.JoinedStr, ast.FormattedValue, ast.Call,
          ast.expr_context, ast.operator, ast.unaryop, ast.boolop, ast.cmpop)
_SCALARS = ("int", "float", "str")
_ARITY = {"int": (1, 2), "round": (1, 2), "min": (2, 99), "max": (2, 99)}
# parts of an item whose V raises as Python does (`/` and `**`: `unchecked` in `remaining`)
_RAISING = (ast.Call, ast.Subscript, ast.Attribute, ast.FloorDiv, ast.Mod, ast.LShift, ast.RShift)


class Retry(Exception):
    """The comprehension sites (`args[0]`) to give an index on a second pass."""


def _site(node):
    return tuple(getattr(node, name, None)
                 for name in ("lineno", "col_offset", "end_lineno", "end_col_offset"))


def _shape(node):
    """The loop names and the operands of a one-`for` comprehension over `enumerate` or
    `zip` that may be given an index, on syntax alone, or None."""
    if not isinstance(node, (ast.ListComp, ast.GeneratorExp)) or len(node.generators) != 1:
        return None
    gen = node.generators[0]
    call = gen.iter
    if (gen.is_async or not isinstance(gen.target, (ast.Tuple, ast.List))
            or not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name)
            or call.keywords or any(isinstance(a, ast.Starred) for a in call.args)):
        return None
    names = gen.target.elts
    if not all(isinstance(n, ast.Name) for n in names) or len({n.id for n in names}) != len(names):
        return None
    operands = call.args
    if call.func.id == "enumerate":
        start = operands[1:]
        if (len(names) != 2 or len(operands) not in (1, 2)
                or start and not (type(start[0]) is ast.Constant and type(start[0].value) is int)):
            return None
        operands = operands[:1]
    elif call.func.id != "zip" or len(operands) < 2 or len(operands) != len(names):
        return None
    return names, operands


def candidates(tree, table):
    """The sites of the comprehensions that may be given an index: each operand a name bound
    once to a list, the element and the filters calling only builtins that leave lists alone
    and binding nothing, and a generator read at once by a builtin."""
    if table is None or any(scope.has_star_import for scope in table.scopes):
        return set()
    nodes = list(ast.walk(tree))
    shaped = [node for node in nodes if _shape(node)]
    if not shaped or any(b.name in _EMITTED for b in table.bindings):
        return set()
    parents = {child: parent for parent in nodes for child in ast.iter_child_nodes(parent)}
    defined = {node._binding: node for node in nodes if isinstance(node, (ast.arg, ast.Name))
               and not isinstance(getattr(node, "ctx", None), ast.Load)
               and getattr(node, "_binding", None) is not None}

    def builtin(node, names):
        return (isinstance(node, ast.Name) and node.id in names
                and getattr(node, "_binding", 0) is None)

    def declared_list(operand):
        binding_id = getattr(operand, "_binding", None)
        if not isinstance(operand, ast.Name) or binding_id not in defined:
            return False
        binding = table.bindings[binding_id]
        if (len(binding.sites) != 1
                or table.scopes[binding.scope].kind not in ("module", "function")):
            return False
        site = defined[binding_id]
        statement = parents.get(site)
        if isinstance(site, ast.arg):
            # `*xs: list[int]` is a tuple of lists
            annotation = None if site in (statement.vararg, statement.kwarg) else site.annotation
        elif isinstance(statement, ast.AnnAssign) and statement.value is not None:
            annotation = statement.annotation
        elif isinstance(statement, ast.Assign) and statement.targets == [site]:
            value = statement.value
            return isinstance(value, (ast.List, ast.ListComp)) or (
                isinstance(value, ast.BinOp) and isinstance(value.op, ast.Mult)
                and isinstance(value.left, ast.List) != isinstance(value.right, ast.List))
        else:
            return False
        if not isinstance(annotation, ast.Subscript) or not isinstance(annotation.value, ast.Name):
            return False
        # `tuple[int, ...]` holds items of one type and never changes
        items = annotation.slice
        return annotation.value.id in ("list", "List") or (
            annotation.value.id in ("tuple", "Tuple") and isinstance(items, ast.Tuple)
            and len(items.elts) == 2 and isinstance(items.elts[1], ast.Constant)
            and items.elts[1].value is Ellipsis)

    def plain(expr):
        # a name `it` would be read as the item of V's `.map(...)`
        return all(isinstance(part, _PLAIN) and not (isinstance(part, ast.Name) and (
            part.id == "it" or not isinstance(part.ctx, ast.Load))) and not (
            isinstance(part, ast.Call) and not builtin(part.func, _PURE_CALLS))
            for part in ast.walk(expr))

    def read_at_once(node):
        user = parents.get(node)
        return isinstance(node, ast.ListComp) or (
            isinstance(user, ast.Call) and len(user.args) == 1 and user.args[0] is node
            and not user.keywords and (builtin(user.func, _CONSUMERS) or (
                isinstance(user.func, ast.Attribute) and user.func.attr == "join"
                and isinstance(user.func.value, ast.Constant)
                and isinstance(user.func.value.value, str))))

    return {_site(node) for node in shaped
            if builtin(node.generators[0].iter.func, ("enumerate", "zip")) and read_at_once(node)
            and all(declared_list(operand) for operand in _shape(node)[1])
            and all(plain(expr) for expr in [node.elt] + node.generators[0].ifs
                    + _shape(node)[1])}


def remaining(tree, sites, types):
    """The sites still holding a comprehension with a tuple of loop names, whose element and
    filters compute with ints, floats and strs only, by the inferred `types`: the values
    `.map(...)` collects and prints as Python does. A bool element is read for its truth by
    `any` or `all` only."""
    def kind(node):
        marks = (getattr(node, "_assumed", None), getattr(node, "_type", None))
        assumed, inferred = (types[t]["k"] if t is not None and types[t]["k"] != "unknown"
                             else None for t in marks)
        if assumed and inferred and assumed != inferred or (
                "float" in (assumed, inferred) and inferred != "float"):
            return None
        return inferred or assumed

    def scalar(expr):
        if isinstance(expr, ast.Constant):
            return type(expr.value) in (int, float, str)
        if isinstance(expr, ast.BinOp):
            # `text % values` formats
            return scalar(expr.left) and scalar(expr.right) and not (
                isinstance(expr.op, ast.Mod) and kind(expr.left) not in ("int", "float"))
        if isinstance(expr, ast.UnaryOp):
            return isinstance(expr.op, (ast.USub, ast.UAdd)) and scalar(expr.operand)
        if isinstance(expr, ast.JoinedStr):
            return all(isinstance(part, ast.Constant) or part.conversion == -1
                       and scalar(part.value) and (part.format_spec is None or all(
                           isinstance(spec, ast.Constant) for spec in part.format_spec.values))
                       for part in expr.values)
        if kind(expr) not in _SCALARS:
            return False
        if isinstance(expr, ast.Subscript):
            index = expr.slice
            bounds = ([index.lower, index.upper, index.step] if isinstance(index, ast.Slice)
                      else [index])
            return all(bound is None or scalar(bound) for bound in bounds)
        if isinstance(expr, ast.Call):
            if not isinstance(expr.func, ast.Name) or expr.func.id not in _PURE_CALLS:
                return False
            # a wrong argument count, a float (inf, nan) to `int` or `round`, text to `float`
            low, high = _ARITY.get(expr.func.id, (1, 1))
            if expr.keywords or not low <= len(expr.args) <= high or expr.func.id == "int" and (
                    len(expr.args) == 2 and kind(expr.args[0]) != "str") or any(kind(arg) == (
                    "str" if expr.func.id == "float" else "float") for arg in expr.args
                    if expr.func.id in ("int", "round", "hex", "oct", "bin", "float")):
                return False
            # `max(1, 2.5)` is an int or a float by the values
            mixed = expr.func.id in ("min", "max") and len({kind(arg) for arg in expr.args}) > 1
            return all(scalar(arg) for arg in expr.args) and not mixed
        return isinstance(expr, (ast.Name, ast.Attribute))

    def condition(expr):
        if isinstance(expr, ast.Compare):
            return all(scalar(part) for part in [expr.left] + expr.comparators)
        if isinstance(expr, ast.BoolOp):
            return all(condition(value) for value in expr.values)
        if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, ast.Not):
            return condition(expr.operand)
        return scalar(expr)

    nodes = list(ast.walk(tree))
    parents = {child: parent for parent in nodes for child in ast.iter_child_nodes(parent)}
    found = set()
    for node in nodes:
        if (isinstance(node, (ast.ListComp, ast.GeneratorExp)) and _site(node) in sites
                and _shape(node)):
            user = parents.get(node)
            called = isinstance(user, ast.Call) and isinstance(user.func, ast.Name) and user.func.id
            truth = isinstance(node, ast.GeneratorExp) and called in ("any", "all")
            parts = [p for expr in [node.elt] + node.generators[0].ifs for p in ast.walk(expr)]
            # `any` and `all` stop at a decisive item, `.map(...)` computes all: none may raise
            eager = truth and any(isinstance(part, _RAISING) for part in parts)
            # V's `/` and float `//`, `%`, `**` give inf or nan where Python raises (int: checked)
            unchecked = any(isinstance(part, ast.BinOp) and (isinstance(part.op, ast.Div) or (
                isinstance(part.op, (ast.FloorDiv, ast.Mod, ast.Pow)) and not (
                    kind(part.left) == kind(part.right) == "int" and not (
                        isinstance(part.op, ast.Pow) and isinstance(part.right, ast.UnaryOp)))))
                for part in parts)
            # V shows a list of strings or floats its own way (`[''']` for `["'"]`, `[+inf]`)
            listed = kind(node.elt) in ("str", "float") and (
                isinstance(node, ast.ListComp) or called in ("list", "tuple"))
            if (not eager and not unchecked and not listed
                    and all(condition(test) for test in node.generators[0].ifs)
                    and (condition if truth else scalar)(node.elt)):
                found.add(_site(node))
    return found


class _Substitute(ast.NodeTransformer):
    def __init__(self, values):
        self.values = values

    def visit_Name(self, node):
        if node.id not in self.values:
            return node
        value = copy.deepcopy(self.values[node.id])
        for part in ast.walk(value):
            ast.copy_location(part, node)
        return value


def rewrite(tree, sites):
    """Give each comprehension at `sites` one index name over `range`."""
    nodes = list(ast.walk(tree))
    used = {node.id for node in nodes if isinstance(node, ast.Name)}
    used.update(node.arg for node in nodes if isinstance(node, ast.arg))
    index = "py2v_index"
    while index in used:
        index += "_"

    def call(name, args):
        return ast.Call(func=ast.Name(id=name, ctx=ast.Load()), args=args, keywords=[])

    def item(operand):
        return ast.Subscript(value=operand, slice=ast.Name(id=index, ctx=ast.Load()),
                             ctx=ast.Load())

    for node in nodes:
        shape = _shape(node) if _site(node) in sites else None
        if shape is None:
            continue
        names, operands = shape
        gen = node.generators[0]
        source = gen.iter
        lengths = [call("len", [copy.deepcopy(operand)]) for operand in operands]
        if source.func.id == "enumerate":
            position = ast.Name(id=index, ctx=ast.Load())
            if len(source.args) == 2 and source.args[1].value != 0:
                position = ast.BinOp(left=position, op=ast.Add(), right=source.args[1])
            values = {names[0].id: position, names[1].id: item(operands[0])}
            bound = lengths[0]
        else:
            values = {name.id: item(operand) for name, operand in zip(names, operands)}
            bound = call("min", lengths)
        substitute = _Substitute(values)
        node.elt = substitute.visit(node.elt)
        gen.ifs = [substitute.visit(test) for test in gen.ifs]
        gen.target = ast.Name(id=index, ctx=ast.Store())
        gen.iter = call("range", [bound])
        for part in (gen.target, gen.iter):
            for inner in ast.walk(part):
                if getattr(inner, "lineno", None) is None:
                    ast.copy_location(inner, source)
