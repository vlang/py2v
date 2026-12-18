# list.insert clamps an index past either end instead of raising IndexError.


class Stack:
    def __init__(self):
        self.items = [1, 2, 3]

    def push_under_top(self, value):
        self.items.insert(-1, value)


class Tree:
    def __init__(self):
        self.log = []

    def insert(self, a, b, c):
        self.log.append(a + b + c)


class Bag:
    def __init__(self):
        self.total = 0

    def insert(self, x):
        self.total += x


def insert_at(xs: list[int], index: int, value: int):
    xs.insert(index, value)


def main():
    xs = [1, 2, 3]
    xs.insert(0, 10)
    print(xs)
    xs.insert(-1, 20)
    print(xs)
    xs.insert(-100, 30)
    print(xs)
    xs.insert(100, 40)
    print(xs)
    xs.insert(2, 50)
    print(xs)
    xs.insert(len(xs), 60)
    print(xs)
    insert_at(xs, -2, 70)
    print(xs)

    empty: list[int] = []
    empty.insert(-1, 5)
    empty.insert(3, 6)
    empty.insert(-7, 4)
    print(empty)

    for i in range(-4, 5):
        ys = [1, 2]
        ys.insert(i, 9)
        print(i, ys)

    words = ["b"]
    words.insert(-5, "a")
    words.insert(9, "c")
    print(words)

    floats = [1.5]
    floats.insert(-1, 0.5)
    floats.insert(5, 2.5)
    print(floats)

    s = Stack()
    s.push_under_top(99)
    s.push_under_top(98)
    print(s.items)

    t = Tree()
    t.insert(1, 2, 3)
    t.insert(4, 5, 6)
    print(t.log)

    b = Bag()
    b.insert(5)
    b.insert(7)
    print(b.total)


if __name__ == "__main__":
    main()
