# A tuple nested in a list or in a dictionary is still a tuple.
from typing import NamedTuple


class Row(NamedTuple):
    values: tuple[float, float]


class Cell:
    value: float

    def __init__(self, value: float) -> None:
        self.value = value

    @property
    def ratio(self) -> float:
        return self.value / 3.0

    @property
    def shout(self) -> str:
        return "AB!"


first = (1.0, 2.0)
second = (3.0, 4.0)
values = [first, second]
labels = [("a'b",), ("c\\d",)]
table = {"first": first, "second's": second}
print(values, labels, table)
print(str(values), str(labels), f"{table!r}")
print([(i / 3.0, 2.0) for i in range(2)])
print(Row(first).values)
c = Cell(6.0)
d = Cell(1.0)
print((c.ratio, d.ratio), (c.shout,))


def key(i: int) -> str:
    print(i)
    return "key"


def item(i: int) -> float:
    print(i)
    return i / 2.0


print({key(1): (item(2),), key(3): (item(4),)})
