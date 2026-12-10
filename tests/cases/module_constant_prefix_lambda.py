"""A lambda's defaults are evaluated when it is defined, so a lambda with a default above a\ncomputed module value keeps the value a local of main."""
PREFIX = lambda x=1 / 0: x
Z = 2
A = Z + 3


def f():
    return A


print(f())
