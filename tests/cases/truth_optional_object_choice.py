from __future__ import annotations


class Node:
    def __init__(self, data: int) -> None:
        self.data = data
        self.next: Node | None = None

    def __repr__(self) -> str:
        return f"Node({self.data})"


def make(n: int) -> Node | None:
    if n <= 0:
        return None
    node = Node(n)
    node.next = Node(n * 10)
    return node


def show(node: Node | None) -> str:
    return str(node.data) if node else "-"


def yes(flag: bool) -> str:
    return "yes" if flag else "no"


class Box:
    def __init__(self) -> None:
        self.head: Node | None = None
        self.spare: Node | None = Node(99)

    def pick(self) -> Node | None:
        return self.head or self.spare

    def after(self) -> Node | None:
        return self.head and self.head.next


def walk(start: Node | None, fallback: Node | None) -> list[int]:
    out: list[int] = []
    node = start or fallback
    while node:
        out.append(node.data)
        node = node.next
    return out


def main() -> None:
    a = make(1)
    b = make(0)
    print(f"{show(a or b)} {show(b or a)} {show(b or b)} {show(b or make(7))} {show(b or Node(8))}")
    print(f"{show(a and a.next)} {show(b and b.next)} {show(a and b)} {show(a and Node(5))}")
    print(a or b, b or b)
    print(f"{b or a} {str(b or a)} {repr(b or b)}")
    items = [a or b, b or b, b and a]
    print(items)
    print(len([x for x in items if x]))
    box = Box()
    print(f"{show(box.pick())} {show(box.after())}")
    box.head = make(3)
    print(f"{show(box.pick())} {show(box.after())} {walk(b, a)} {walk(a.next if a else None, b)}")
    picked = b or a
    print(f"{yes(picked is a)} {yes(picked is b)} {yes(picked == a)} {yes(picked != a)}")
    print(f"{yes((b or a) is a)} {yes((b or make(1)) == a)}")
    print(f"{yes((a and a.next) is None)} {yes((b and b.next) is None)} {(a or b).data}")


main()
