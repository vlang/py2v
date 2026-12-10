from __future__ import annotations

from dataclasses import dataclass


class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next: Node | None = None

    def same_as(self, other: Node) -> bool:
        return self == other

    def follows(self, other: Node) -> bool:
        return other.next == self


@dataclass
class Item:
    value: int
    next: Item | None = None


def main() -> None:
    first = Node(5)
    second = Node(5)
    print(first.next == second.next, first.next != second.next)
    first.next = Node(7)
    second.next = Node(7)
    print(first.next == second.next, first.next != second.next, first.next is second.next)
    second.next = first.next
    print(first.next == second.next, first.next != second.next, first.next is second.next)
    print(first.next == second, second == first.next, first == second, first == first)
    print(first.next.next == second.next.next, first.next.next == None, first.next != None)
    nodes: list[Node] = [first, second, first]
    print(nodes[0] == nodes[1], nodes[0] == nodes[2], nodes[0] != nodes[1])
    same = [node == first for node in nodes]
    other = [node != second for node in nodes]
    print(same[0], same[1], same[2], other[0], other[1])
    for node in nodes:
        print(node == second, node != first, end=" ")
    print()
    print(first.same_as(second), first.same_as(nodes[2]), first.next.follows(second))
    print(Item(1) == Item(1), Item(1, Item(2)) == Item(1, Item(3)))


main()
