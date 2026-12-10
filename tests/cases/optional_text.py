# A value py2v emits as a V Optional shows as Python shows it wherever it becomes text.


class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __str__(self) -> str:
        return f"({self.x}, {self.y})"

    def __repr__(self) -> str:
        return f"Point({self.x}, {self.y})"


class Tag:
    def __init__(self, name: str) -> None:
        self.name = name

    def __repr__(self) -> str:
        return "Tag " + self.name


class Shelf:
    def __init__(self, count: int | None, label: str | None) -> None:
        self.count: int | None = count
        self.label: str | None = label
        self.ratio: float | None = None

    def first(self) -> int | None:
        return self.count

    @staticmethod
    def parse(text: str) -> int | None:
        return int(text) if text.isdigit() else None


class Drawer(Shelf):
    pass


def half(n: int) -> int | None:
    if n % 2 == 0:
        return n // 2
    return None


def find(points: list[Point], x: int) -> Point | None:
    for p in points:
        if p.x == x:
            return p
    return None


def tagged(name: str) -> Tag | None:
    return Tag(name) if name else None


def main() -> None:
    print(half(8), half(7))
    print(f"{half(8)} {half(7)}")

    points = [Point(1, 2), Point(3, 4)]
    print(find(points, 3), find(points, 5))
    print([find(points, 1), find(points, 5)])
    print(f"{find(points, 1)!r} {find(points, 1)}")
    print(tagged("a"), tagged(""), [tagged("b")])

    shelf = Shelf(4, None)
    print(shelf.count, shelf.label, shelf.ratio, shelf.first())
    print(f"{shelf.count} {shelf.label!r}", [shelf.count, shelf.first()])
    shelf.count = None
    shelf.label = "top"
    shelf.ratio = 0.5
    print(shelf.count, shelf.label, shelf.ratio, shelf.first())
    print(f"{shelf.count} {shelf.label!r}", [shelf.label], {"r": shelf.ratio})

    drawer = Drawer(None, "low")
    print(drawer.first(), drawer.label, Shelf.parse("12"), Shelf.parse("x"))

    print(later(1), later(0), (later(1), 2.5), {"k": half(2)})
    print("%s and %r, %d" % (half(8), later(1), half(4)), "%r" % later(0), "%s" % (half(3),))
    print("{} or {n}".format(half(7), n=later(1)), "{}".format(shelf.label))


def later(n: int) -> str | None:
    return "set" if n else None


main()
