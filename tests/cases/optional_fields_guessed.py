class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next = None

    def __repr__(self) -> str:
        return f"Node({self.value})"


class Stack:
    def __init__(self) -> None:
        self.top = None
        self.size = 0

    def push(self, value: int) -> None:
        node = Node(value)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self) -> int:
        node = self.top
        self.top = node.next
        self.size -= 1
        return node.value

    def peek(self) -> int:
        return self.top.value

    def total(self) -> int:
        result = 0
        cur = self.top
        while cur is not None:
            result += cur.value
            cur = cur.next
        return result


class Queue:
    def __init__(self) -> None:
        self.front = None
        self.back = None

    def put(self, value: int) -> None:
        node = Node(value)
        if self.back is None:
            self.front = self.back = node
        else:
            self.back.next = node
            self.back = node

    def get(self) -> int:
        node = self.front
        self.front = node.next
        if self.front is None:
            self.back = None
        return node.value

    def size(self) -> int:
        count = 0
        node = self.front
        while node is not None:
            count += 1
            node = node.next
        return count


def main() -> None:
    stack = Stack()
    print(stack.top is None, stack.size, stack.total(), stack.top)
    for i in range(4):
        stack.push(i * 10)
    print(stack.peek(), stack.total(), stack.size, stack.top.next.value)
    first = stack.top
    print(first is stack.top, first.next is stack.top.next, first.next is first)
    print(first == stack.top, first.next == stack.top.next, first.next == first, first != stack.top)
    print(stack.top, first.next, f"<{first.next.next}>", str(first))
    print(stack.pop(), stack.pop(), stack.peek(), stack.top.next.next is None)
    first.value = 99
    print(stack.total(), first.next.value, first.next)
    print(stack.pop(), stack.pop(), stack.top is None, stack.size)
    queue = Queue()
    for word in ["a", "b", "c"]:
        queue.put(len(word) + queue.size())
    print(queue.get(), queue.get(), queue.front is queue.back, queue.back.next is None)
    print(queue.front == queue.back, queue.front)
    print(queue.get(), queue.front is None, queue.back is None, queue.front == queue.back)


main()
