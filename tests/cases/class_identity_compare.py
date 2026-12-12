from typing import Any


class Box:
    val: int
    tag: Any

    def __init__(self, val: int, tag: Any) -> None:
        self.val = val
        self.tag = tag


a = Box(1, 2)
b = Box(1, 2)
print(a == a, a == b, a != b, b != b)
c = a
print(c == a, a != c, "same" if c == a else "other")
