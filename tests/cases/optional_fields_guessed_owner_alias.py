class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next = None


class Queue:
    def __init__(self) -> None:
        self.head = None
        self.tail = None

    def put(self, value: int) -> None:
        node = Node(value)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def get(self) -> int:
        node = self.head
        self.head = node.next
        if self.head is None:
            self.tail = None
        return node.value


queue = Queue()
other = queue
other.put(1)
queue.put(2)
print(queue.get(), other.get(), queue.head is None)
