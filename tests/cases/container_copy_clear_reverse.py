class Box:
    def __init__(self, value: int) -> None:
        self.value = value

    def copy(self) -> int:
        return self.value + 1


class Tagger:
    def __init__(self, name: str) -> None:
        self.name = name

    def copy(self, tag: str) -> str:
        return self.name + ":" + tag

    def clear(self, n: int) -> int:
        return n * 2

    def reverse(self, k: int) -> int:
        return k - 1


def main():
    xs = [3, 1, 2]
    ys = xs.copy()
    ys.append(9)
    print(xs, ys)
    d = {"a": 1, "b": 2}
    e = d.copy()
    d.clear()
    print(len(d), len(e))
    s = {1, 2}
    u = s.copy()
    print(len(s), len(u))
    xs.reverse()
    print(xs)
    xs.clear()
    print(len(xs), len(ys))
    b = Box(4)
    print(b.copy())
    g = Tagger("g")
    print(g.copy("x"))
    print(g.clear(5))
    print(g.reverse(7))


if __name__ == "__main__":
    main()
