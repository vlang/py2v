"""A `__repr__` that writes `!r` of a str field shows the field quoted, as Python does, where a
list, a tuple or a named list of such objects is printed."""


class Node:
    def __init__(self, value: str) -> None:
        self.value = value
        self.next: "Node | None" = None

    def __repr__(self) -> str:
        return f"N({self.value!r})"


a = Node("hello")
print([a])
print((a,))
nodes: list[Node] = [a]
print(nodes)
