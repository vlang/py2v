"""A computed module value reading a name bound only below it raises NameError in Python, so\nit stays a local of main."""
A = LATE + 3
LATE = 2


def f():
    return A


print(f())
