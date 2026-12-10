"""A class body runs when the class is defined: one reading a name bound only below it raises\nNameError in Python, so a computed module value below it stays a local of main."""
class K:
    X = LATE


LATE = 2
A = LATE + 3


def f():
    return A


print(f())
