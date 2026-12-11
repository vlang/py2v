class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next = None

    def __repr__(self):
        return f"Node({self.value}, {self.next})"


first = Node(1)
first.next = Node(2)
print(first, first.next.value)
