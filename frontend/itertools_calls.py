"""Calls of itertools functions that the backend writes as plain V loops.

A call is translated only where it is the itertools function: a name imported from
itertools, or a member of the module imported as itertools, bound nowhere else. `count`
is translated only as the whole iterable of a `for` statement whose name nothing else
assigns.
"""

import ast

FUNCTIONS = ("count",)
API = "__py2v__.itertools_"


def _binding(node):
    return getattr(node, "_binding", None)


def _literal(node):
    """The value of an int literal, negative or not, or None."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        value = _literal(node.operand)
        return -value if value is not None else None
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    return None


def _shape(name, call):
    """The iterables and the integer arguments of a call written as translated, or None."""
    if any(isinstance(arg, ast.Starred) for arg in call.args) or call.keywords:
        return None
    if len(call.args) > 2 or len(call.args) == 2 and _literal(call.args[1]) is None:
        return None
    return [], call.args


class _Calls:
    def __init__(self, tree, table):
        self.tree = tree
        self.table = table
        self.parents = {}
        for node in ast.walk(tree):
            for child in ast.iter_child_nodes(node):
                self.parents[id(child)] = node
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
        """The `for` statement whose whole iterable is `call`."""
        parent = self.parents.get(id(call))
        if isinstance(parent, ast.For) and parent.iter is call:
            return parent
        return None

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

    def target_fits(self, name, call, target):
        if not isinstance(target, ast.Name) or _binding(target) is None:
            return False
        # The loop counter is the name itself: nothing else may assign it.
        return len(self.table.bindings[_binding(target)].sites) == 1


def candidates(tree, table):
    """Set `_itertools` on each call that is translated if its arguments have the types
    `confirm` asks for, and return whether there is one."""
    if table is None or any(scope.has_star_import for scope in table.scopes):
        return False
    calls = _Calls(tree, table)
    if not calls.names and not calls.modules:
        return False
    found = False
    for call in ast.walk(tree):
        if not isinstance(call, ast.Call) or getattr(call, "_api", ""):
            continue
        name = calls.callee(call)
        loop = calls.loop(call) if name else None
        shape = _shape(name, call) if loop else None
        if shape is None or not calls.target_fits(name, call, loop.target):
            continue
        if name == "count" and calls.underscore_escapes(loop):
            continue
        call._itertools = name
        found = True
    return found


def confirm(tree, facts):
    """Mark each candidate whose integer arguments are ints with `_api`, which names the
    function and the kind of its items; drop the others. Return whether one was dropped."""
    def entry(node):
        type_id = getattr(node, "_assumed", None)
        if type_id is None:
            type_id = getattr(node, "_type", None)
        return facts.types[type_id] if facts is not None and type_id is not None else {}

    dropped = False
    for call in ast.walk(tree):
        name = getattr(call, "_itertools", "")
        if not name:
            continue
        _, counts = _shape(name, call)
        if any(entry(n).get("k") != "int" for n in counts):
            _drop(call)
            dropped = True
            continue
        call._api = API + name + ":int"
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
