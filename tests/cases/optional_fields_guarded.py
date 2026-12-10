class Node:
    def __init__(self, val: int) -> None:
        self.val = val
        self.next: Node | None = None
        self.left: Node | None = None


def weigh(node: Node) -> int:
    return node.val * 10


def grow(node: Node) -> None:
    node.left = Node(node.val + 1)


def total(node: Node) -> int:
    # Nothing after the test can set `next` to None: V narrows it, and it is passed on as is.
    if node.next is not None:
        result = weigh(node.next) + total(node.next)
        grow(node)
        return result
    return weigh(node)


def drain(node: Node) -> int:
    # The loop writes the field the outer test is about: that test goes through a helper.
    count = 0
    if node.next is not None:
        for _ in range(2):
            if node.next is not None:
                count += node.next.val
            node.next = None
    return count


head = Node(1)
head.next = Node(2)
head.next.next = Node(3)
print(total(head))
print(head.left.val, head.next.left.val)
print(drain(head), head.next is None)
