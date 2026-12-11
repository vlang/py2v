class Node:
    def __init__(self, val: int) -> None:
        self.val = val
        self.next = None


class Stack:
    def __init__(self) -> None:
        self.top = None

    def push(self, val: int) -> None:
        node = Node(val)
        node.next = self.top
        self.top = node

    def peek(self) -> int:
        return self.top.val

    def clear(self) -> None:
        self.top = None


stack = Stack()
stack.push(1)
stack.push(2)
print(stack.peek(), stack.top.next.val)
stack.clear()
print(stack.top is None)
print(stack.peek())
