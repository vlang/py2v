class Node:
    def __init__(self, x: int) -> None:
        self.x = x
        self.next: Node | None = None


class Stack:
    def __init__(self) -> None:
        self.top: Node | None = None
        self.size = 0

    def push(self, x: int) -> None:
        node = Node(x)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self) -> int:
        x = self.top.x
        self.top = self.top.next
        self.size -= 1
        return x

    def peek(self) -> int:
        return self.top.x


def fill(stack: Stack, upto: int) -> None:
    for x in range(upto):
        stack.push(x)


def total(stack: Stack) -> int:
    result = 0
    node = stack.top
    while node:
        result += node.x
        node = node.next
    return result


def build(upto: int) -> Stack:
    stack = Stack()
    fill(stack, upto)
    return stack


def main() -> None:
    first = Stack()
    fill(first, 3)
    first.push(10)
    print(first.size, first.peek(), total(first))
    second = build(4)
    print(second.size, second.pop(), second.peek(), total(second))
    print(first.size, first.pop(), first.pop(), total(first))
    print(build(2).peek(), first.top.next.x, first.top.next.next is None)


main()
