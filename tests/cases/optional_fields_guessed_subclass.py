class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next = None


class Stack:
    def __init__(self) -> None:
        self.top = None

    def push(self, value: int) -> None:
        node = Node(value)
        node.next = self.top
        self.top = node


class CountingStack(Stack):
    def __init__(self) -> None:
        super().__init__()
        self.count = 0

    def push(self, value: int) -> None:
        super().push(value)
        self.count += 1


class Item:
    def __init__(self, value: int) -> None:
        self.value = value
        self.link = None


class Special(Item):
    def __init__(self, value: int) -> None:
        super().__init__(value)
        self.tag = "special"


stack = CountingStack()
stack.push(1)
stack.push(2)
print(stack.top.value, stack.top.next.value, stack.count)
item = Item(1)
item.link = Item(2)
print(item.link.value)
item.link = Special(3)
print(item.link.value, item.link.tag)
