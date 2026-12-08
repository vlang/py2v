pyrt = 23
d: dict[str, int] = {"a": 3}
print(pyrt, d["a"])


def f(pyrt: int, m: dict[str, int]) -> int:
    return pyrt + m["a"]


def g() -> int:
    pyrt = 9
    e: dict[str, int] = {"a": 3}
    return pyrt + e["a"]


print(f(9, {"a": 3}))
print(g())
