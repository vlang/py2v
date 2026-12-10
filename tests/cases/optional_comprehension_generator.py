def f(n: int) -> int | None:
    return n if n else None


print([v for v in (f(i) for i in [1, 0])])
gen = (f(i) for i in [0, 3, 0])
print([v for v in gen])
