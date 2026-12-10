class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next = None


cursor = None
for step in range(3):
    node = Node(step)
    node.next = cursor
    cursor = node
print(cursor.value, cursor.next.value, cursor.next.next.next is None)
cursor = None
print(cursor)
