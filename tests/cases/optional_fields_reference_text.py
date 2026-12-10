from __future__ import annotations


class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next: Node | None = None

    def __repr__(self) -> str:
        return f"Node({self.value})"


class Leaf:
    def __init__(self, name: str) -> None:
        self.name = name
        self.parent: Leaf | None = None

    def __str__(self) -> str:
        return f"leaf {self.name}"


class Pair:
    def __init__(self, key: int) -> None:
        self.key = key
        self.other: Pair | None = None

    def __repr__(self):
        return "Pair(" + str(self.key) + ")"


def main() -> None:
    node = Node(1)
    node.next = Node(2)
    print(node, str(node), repr(node), f"<{node}>", "%s" % node)
    print([node], node.next, f"{node!r}", node.next.next)
    leaf = Leaf("a")
    leaf.parent = Leaf("b")
    print(leaf, str(leaf), f"[{leaf}]", "%s!" % leaf, leaf.parent)
    pair = Pair(3)
    print(pair, str(pair), f"({pair})")


main()
