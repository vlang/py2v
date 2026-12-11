"""A concatenation of lists of objects keeps master's emission: V copies an object by value
into a new array, where Python's new list holds the same object, so a later change to it would
not show."""


class C:
    def __init__(self, x: int) -> None:
        self.x = x


a = [C(2)]
b = a + [C(3)]
a[0].x = 9
print(b[0].x)
