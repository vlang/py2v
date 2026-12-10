class Node:
    def __init__(self, n: int):
        self.n = n
        self.next: Node | None = None


def get(n: int) -> Node | None:
    return Node(n) if n else None


print(str(get(0)), repr(get(0)))
print(str(get(2)).startswith("<__main__.Node object at 0x"))
