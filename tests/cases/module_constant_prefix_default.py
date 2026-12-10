"""A default argument is evaluated when its definition runs and may raise, so a computed
module value below a definition with a non-literal default stays a local of main."""


def g(x=1 / 0):
    return x


Z = 2
A = Z + 3


def f():
    return A


print(f())
