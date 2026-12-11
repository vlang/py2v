from __future__ import annotations


class Node:
    def __init__(self, data: int) -> None:
        self.data = data
        self.next: Node | None = None


def make(n: int) -> Node:
    print(f"make {n}")
    node = Node(n)
    if n > 1:
        node.next = Node(n * 10)
    return node


def show(node: Node | None) -> str:
    return str(node.data) if node else "-"


def main() -> None:
    spare: Node | None = None
    print(show(make(1).next or spare))
    print(show(make(2).next or spare))
    print(show(make(3).next and make(4).next))


main()
