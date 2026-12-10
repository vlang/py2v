class Node:
    def __init__(self, x: int) -> None:
        self.x = x
        self.next: Node | None = None


class Stack:
    def __init__(self) -> None:
        self.top: Node | None = None


def same(stack: Stack) -> Stack:
    return stack


def main() -> None:
    stack = Stack()
    other = same(stack)
    other.top = Node(4)
    print(stack.top.x)


main()
