"""A module statement reading a name bound only below it raises NameError in Python, so a\ncomputed module value below it stays a local of main."""
PREFIX = LATE
LATE = 2
A = LATE + 3


def f():
    return A


print(f())
