from __future__ import annotations


class Node:
    def __init__(self, data: int) -> None:
        self.data = data
        self.next: Node | None = None


class Stack:
    def __init__(self) -> None:
        self.top: Node | None = None

    def push(self, data: int) -> None:
        node = Node(data)
        node.next = self.top
        self.top = node

    def peek(self) -> int | None:
        return self.top.data if self.top is not None else None


def main() -> None:
    stack = Stack()
    other = stack
    other.push(4)
    if stack.peek():
        print(f"top {stack.peek()}")
    else:
        print("empty")


main()
