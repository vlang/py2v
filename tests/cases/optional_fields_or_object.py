class Node:
    def __init__(self, n: int):
        self.n = n
        self.next: Node | None = None


a = Node(1)
a.next = Node(2)
print(a.next is a.next, a.next is not None)
print((a.next or Node(4)).n)
print(a.next or Node(4))
