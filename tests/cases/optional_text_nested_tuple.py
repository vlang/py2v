# A tuple display inside a tuple display of values that may be None shows its own items as
# Python shows them.


def f(n: int) -> int | None:
    return n if n > 0 else None


print((f(3), (f(-1), f(2))))
print((f(1), (f(2), f(0))))
print((f(1), (f(2), f(0)), f(3)))
print((f(1), (f(2),)), ((f(0), "a"), 2.5))
print(repr((f(1), (f(2), f(0)))))
print(str((f(1), (f(2), f(0)))))
