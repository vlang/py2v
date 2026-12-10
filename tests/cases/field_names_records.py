from dataclasses import dataclass
from typing import NamedTuple


@dataclass
class Point:
    X: int
    Y: int = 0
    x: int = -1
    Label: str = "p"


class Size(NamedTuple):
    W: int
    H: float


p = Point(X=3, Y=4)
q = Point(1, Label="q")
print(p)
print(q, repr(q), p == Point(3, 4))
print(p.X + p.Y, q.X, q.x, q.Label)
s = Size(H=2.5, W=3)
print(s, s.W * s.H)
print(Size(5, 1.0))
