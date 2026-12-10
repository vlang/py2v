"""An object of a class V holds by reference shows as Python shows it: `print(self)` inside a
method, `repr` inside a list or tuple, and `%r` with a width, left alignment or a precision and text after it."""


class Node:
    def __init__(self, value: int) -> None:
        self.value = value
        self.next: "Node | None" = None

    def __str__(self) -> str:
        return "S"

    def __repr__(self) -> str:
        return f"N({self.value})"

    def talk(self) -> None:
        print(self)


a = Node(1)
a.talk()
print([a])
print((a,))
nodes: list[Node] = [a]
print(nodes)
print("%10r|" % a)
print("%-10r|" % a)
print("%10.2r|" % a)
print("%2.3r|%5.1r" % (a, a))
