class Node:
    def __init__(self, n: int):
        self.n = n
        self.next: Node | None = None


a = Node(1)
a.next = Node(2)
alias = a
if a.next is not None:
    print(a.next.n)
    try:
        print("try")
    finally:
        alias.next = None
print("done", a.next is None)

b = Node(1)
b.next = Node(3)
other = b
if b.next is not None:
    print(b.next.n)
    with open("/dev/null") as f:
        other.next = None
print("done", b.next is None)
