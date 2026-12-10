from __future__ import annotations


class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next = None

    def __repr__(self) -> str:
        return f"Node({self.value})"


class Chain:
    def __init__(self) -> None:
        self.head = None

    def add(self, value: int) -> None:
        node = Node(value)
        node.next = self.head
        self.head = node

    def first(self) -> Node | None:
        return self.head

    def clear(self) -> None:
        self.head = None


def describe(node: Node | None) -> str:
    if node is None:
        return "empty"
    return f"{node.value} then {node.next}"


def total(node: Node | None) -> int:
    result = 0
    while node is not None:
        result += node.value
        node = node.next
    return result


def build(count: int) -> Node | None:
    cursor = None
    for step in range(count):
        node = Node(step)
        node.next = cursor
        cursor = node
    return cursor


chain = Chain()
print(describe(chain.head), total(chain.head), chain.first() is None, chain.head == None)
chain.add(1)
chain.add(2)
print(describe(chain.head), total(chain.first()), chain.head.next, chain.head)
held: list[Node | None] = [chain.head, chain.head.next, chain.head.next.next]
print(held, held[0] is chain.head, held[1] == chain.head.next, held[2] is None)
last = chain.head.next
chain.clear()
print(describe(chain.head), chain.head is None, chain.first() == None, last, last.next)
chain.add(5)
print(chain.head, chain.head.next is None, chain.head == last, describe(chain.first()))
built = build(3)
print(built, built.next, total(built), describe(built), build(0), describe(build(0)))
