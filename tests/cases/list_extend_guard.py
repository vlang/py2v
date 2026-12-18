# A class of the program keeps its own `extend`, whatever its arity; a list appends.
class Counter:
    def __init__(self) -> None:
        self.total = 0

    def extend(self) -> None:
        self.total += 1


class Single:
    def __init__(self) -> None:
        self.items: list[int] = []

    def extend(self, x: int) -> int:
        self.items.extend([x, x * 10])
        return len(self.items)


class Pair:
    def __init__(self) -> None:
        self.sum = 0

    def extend(self, a: int, b: int) -> None:
        self.sum += a * b


xs = [1, 2]
xs.extend([3, 4])
other = [5, 6]
xs.extend(other)
xs.extend(xs)
print(xs)

c = Counter()
c.extend()
c.extend()
print(c.total)

s = Single()
s.extend(4)
print(s.extend(7), s.items)

p = Pair()
p.extend(3, 5)
p.extend(2, 4)
print(p.sum)
