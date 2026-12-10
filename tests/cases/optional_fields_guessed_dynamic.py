class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next = None
        self.prev = None


first = Node(1)
second = Node(2)
first.next, second.prev = second, first
print(first.next.value, second.prev.value)
del first.next
print(hasattr(first, "next"))
