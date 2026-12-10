"""A module statement above a computed value whose own value could raise in Python (a
subscript, a builtin of an argument it rejects) keeps the value a local of main: V would not
stop where Python does."""
X = [1][5]
Z = 2
A = Z + 3


def f():
    return A


print(f())
