class Node:
    def __init__(self, val: int) -> None:
        self.val = val
        self.next: Node | None = None


def drop(node: Node) -> None:
    node.next = None


def after(head: Node, other: Node) -> int:
    if head.next is not None:
        drop(other)
        return head.next.val
    return -1


first = Node(1)
first.next = Node(2)
other = Node(3)
print(after(first, other))
alias = first
if first.next is not None:
    print(first.next.val)
print(after(first, alias))
