class Node:
    def __init__(self, val: int) -> None:
        self.val = val
        self.next: Node | None = None


def second(head: Node) -> int:
    return head.next.val


first = Node(1)
first.next = Node(2)
total = second(first)
second(Node(total))
