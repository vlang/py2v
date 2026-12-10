from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Item:
    val: int
    next: Item | None = None


class Link:
    next: Link | None = None

    def __init__(self, name: str) -> None:
        self.name = name


def find(head: Item | None, val: int) -> Item | None:
    node = head
    while node:
        if node.val == val:
            return node
        node = node.next
    return None


def last_name(link: Link | None) -> str:
    if link is None:
        return "nothing"
    while link.next is not None:
        link = link.next
    return link.name


def pick(first: Link | None, second: Link) -> Link:
    return first or second


def weigh(item: Item) -> int:
    return item.val * 2


def third(head: Item) -> int:
    if head.next is not None:
        if head.next.next is not None:
            return weigh(head.next.next)
    return -1


def main() -> None:
    tail = Item(3)
    head = Item(1, Item(2, tail))
    hit = find(head, 3)
    miss = find(head, 9)
    print(hit is tail, hit is head, hit is None, miss is None, miss is not None)
    if hit:
        print(hit.val, head.next.next.val, head.next.next.next is None)
    if not miss:
        print("miss")
    print(third(head), third(tail), third(Item(5, Item(6))))
    slots: list[Item | None] = []
    slots.append(None)
    slots.append(head)
    slots.append(None)
    slots.append(tail)
    for slot in slots:
        if slot is None:
            print("empty")
        else:
            print(slot.val)
    print(slots[1] is head, slots[0] is None, slots[3].val)
    x: Item | None = None
    print(x is None)
    x = Item(1)
    print(x is None, x.val, x.next is None)
    x.next = tail
    tail.val = 30
    print(x.next.val, x.next is tail)
    a = Link("a")
    b = Link("b")
    print(a.next is None, last_name(a), last_name(None))
    a.next = b
    print(a.next.name, last_name(a), a.next is b, a.next is a)
    b.next = Link("c")
    print(a.next.next.name, last_name(a), last_name(b.next), b.next.next is None)
    print(pick(None, b).name, pick(a, b).name, pick(a.next, a).name, pick(b.next.next, a).name)


main()
