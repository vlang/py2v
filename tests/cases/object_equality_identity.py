from __future__ import annotations

from dataclasses import dataclass


class Node:
    def __init__(self, data: int) -> None:
        self.data = data
        self.next: Node | None = None


@dataclass
class Cell:
    data: int
    next: Cell | None = None


def find(head: Node | None, data: int) -> Node | None:
    node = head
    while node is not None:
        if node.data == data:
            return node
        node = node.next
    return None


def yes(flag: bool) -> str:
    return "yes" if flag else "no"


def main() -> None:
    a = Node(1)
    b = Node(1)
    a.next = b
    print(f"{yes(a == b)} {yes(a != b)} {yes(a == a)}")
    print(f"{yes(find(a, 1) == a)} {yes(find(a, 2) == None)} {yes(a.next == b)}")
    first = find(a, 1)
    again = find(a, 1)
    print(f"{yes(first == again)} {yes(first != b)} {yes(first == None)}")
    c = Cell(1)
    d = Cell(1)
    print(f"{yes(c == d)} {yes(c != d)}")


main()
