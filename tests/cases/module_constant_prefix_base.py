"""Creating a subclass runs its base's __init_subclass__, so a computed module value below a
class with a base stays a local of main."""


class B:
    def __init_subclass__(cls):
        print("SIDE")


class C(B):
    pass


Z = 2
A = Z + 3


def f():
    return A


print(f())
