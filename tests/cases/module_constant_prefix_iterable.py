"""A builtin that iterates its argument raises in Python for an int, so a call of one on an
int above a computed value keeps the value a local of main."""
PREFIX = tuple(3)
Z = 2
A = Z + 3


def f():
    return A


print(f())
