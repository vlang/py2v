class Stack:
    def __init__(self) -> None:
        self.items: list[int] = []

    def push(self, item: int) -> None:
        self.items.append(item)

    def pop(self) -> int:
        return self.items.pop()


def drain(stack: Stack) -> int:
    total = 0
    while stack.items:
        total += stack.pop()
    return total


s = Stack()
for i in range(6):
    s.push(i)
print(s.pop() * 10, s.items)
print(s.pop() * 10, len(s.items), sep=", ")
print("top", s.pop() * 3, "rest", s.items, end=".\n")
print(drain(s) * 2, s.items, len(s.items) * 5)
for i in range(4):
    s.push(i)
text = "top " + str(s.pop()) + " rest " + str(s.items)
print(text)
print("top " + str(s.pop() * 2) + " rest " + str(s.items), s.items)
