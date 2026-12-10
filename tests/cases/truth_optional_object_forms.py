from __future__ import annotations


class Node:
    def __init__(self, data: int) -> None:
        self.data = data
        self.next: Node | None = None


class Chain:
    def __init__(self) -> None:
        self.head: Node | None = None

    def push(self, data: int) -> None:
        node = Node(data)
        node.next = self.head
        self.head = node

    def locate(self, data: int) -> Node | None:
        node = self.head
        while node:
            if node.data == data:
                return node
            node = node.next
        return None

    def first(self) -> int:
        return self.head.data if self.head else -1

    def second(self) -> int:
        if self.head and self.head.next:
            return self.head.next.data
        return -1

    def contains(self, data: int) -> bool:
        if self.locate(data):
            return True
        return False


def yes(flag: bool) -> str:
    return "yes" if flag else "no"


def total(head: Node | None) -> int:
    s = 0
    node = head
    while node:
        s += node.data
        node = node.next
    return s


def last(head: Node | None) -> int:
    if not head:
        return -1
    while head.next:
        head = head.next
    return head.data


def both(a: Node | None, b: Node | None) -> str:
    if a:
        if b:
            return "both"
        return "first"
    return "second" if b else "neither"


def checked(head: Node | None) -> int:
    assert head
    return head.data


def evens(head: Node | None) -> list[int]:
    out: list[int] = []
    node = head
    while node and node.data < 9:
        if node.data % 2 == 0:
            out.append(node.data)
        node = node.next
    return out


def main() -> None:
    chain = Chain()
    print(f"{chain.first()} {chain.second()} {yes(chain.contains(1))}")
    print(f"{total(chain.head)} {last(chain.head)}")
    for i in range(1, 6):
        chain.push(i)
    print(f"{chain.first()} {chain.second()} {yes(chain.contains(3))} {yes(chain.contains(7))}")
    print(f"{total(chain.head)} {last(chain.head)} {evens(chain.head)} {checked(chain.head)}")
    found = chain.locate(4)
    print(f"{found.data if found else -1} {yes(not chain.locate(8))} {yes(bool(chain.locate(2)))}")
    print(f"{both(chain.head, None)} {both(None, chain.head)}")
    print(f"{both(chain.head, found)} {both(None, None)}")


main()
