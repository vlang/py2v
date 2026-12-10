class Node:
    def __init__(self, x: int) -> None:
        self.x = x
        self.next: Node | None = None


class Stack:
    def __init__(self) -> None:
        self.top: Node | None = None


def show(stack: Stack, other: Stack) -> None:
    other.top = Node(7)
    print(stack.top.x)


def main() -> None:
    stack = Stack()
    show(stack, stack)


main()
