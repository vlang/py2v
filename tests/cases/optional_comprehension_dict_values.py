def f(n: int) -> int | None:
    return n if n else None


items = {"a": f(1), "b": f(0)}
print([v for v in items.values()])
more = {"x": f(2), "y": f(0), "z": f(5)}
print([v for v in more.values()])
