class Bag:
    def __init__(self) -> None:
        self.items: list[int] = []

    def add(self, x: int) -> None:
        self.items.append(x)

    def __len__(self) -> int:
        return len(self.items)


class Box(Bag):
    pass


def size(b: Bag) -> int:
    return len(b) * 10


b = Bag()
b.add(3)
b.add(4)
x = Box()
x.add(1)
print(len(b), len(b) + 1, size(b), len(x), [len(b), len(x)], len(b) > len(x), len([1, 2, 3]))
t = (len(b), len(x))
d = {"b": len(b)}
print(t, d, abs(len(b) - 10), -len(x), len(b) // 2, f"{len(b):>3}")
