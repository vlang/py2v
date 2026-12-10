"""A builtin call above a computed value keeps it a local of main unless the call cannot raise:
`chr(-1)` raises ValueError in Python."""
PREFIX = chr(-1)
Z = 2
A = Z + 3


def f():
    return A


print(f())
