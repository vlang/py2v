class Node:
    def __init__(self, x: int) -> None:
        self.x = x
        self.next: Node | None = None


class Stack:
    def __init__(self) -> None:
        self.top: Node | None = None


def main() -> None:
    stack = Stack()
    other = stack
    other.top = Node(1)
    print(stack.top.x)


main()
