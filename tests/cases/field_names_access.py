from typing import Optional


class Base:
    def __init__(self) -> None:
        self.N = 4
        self.Name = "base"


class Child(Base):
    def __init__(self) -> None:
        super().__init__()
        self.M = self.N * 2

    def same(self, other: "Child") -> bool:
        return self.N == other.N and self.M == other.M


class Node:
    def __init__(self, Val: int) -> None:
        self.Val = Val
        self.Next: Optional["Node"] = None


def double(n: int) -> int:
    return n * 2


def first(c: Child) -> int:
    return c.M


c = Child()
d = Child()
d.N = 5
print(c.Name, c.N, c.M, c.same(d), c.same(Child()))
setattr(d, "M", 11)
print(getattr(c, "M"), hasattr(c, "Name"), d.M)
head = Node(1)
head.Next = Node(2)
if head.Next is not None:
    print(head.Val + head.Next.Val)
values = [c.N, d.N]
table = {"n": c.N, "m": first(c)}
print(values, table, double(c.M), c.N < d.N, max(c.N, d.N), f"{d.N:>3}|")
