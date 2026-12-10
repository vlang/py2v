"""A decorator runs when its definition does, so a computed module value below one stays a
local of main."""


@print("SIDE")
def g():
    pass


Z = 2
A = Z + 3


def f():
    return A


print(f())
