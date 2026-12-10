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


def show(value: int | None, name: str | None, flag: bool | None) -> None:
    print(value, name, flag)
    print(str(value) + "|" + str(name))
    print(repr(value), repr(name), repr(flag))
    print(f"{value} {name!r} {flag}")
    print("%s and %s" % (value, name))
    print("%r, %s, %r" % (name, flag, value), "%r" % name)
    print("{} or {n}".format(value, n=name))
    print([value, value], (name, flag), {"k": value})


def main() -> None:
    show(3, "it's", True)
    show(None, None, None)

    print(half(8), half(7))
    print(f"{half(8)} {half(7)}")
    ratio: float | None = None
    print(ratio, [ratio], str(ratio))
    ratio = 2.0
    print(ratio, [ratio], str(ratio))

    points = [Point(1, 2), Point(3, 4)]
    print(find(points, 3), find(points, 5))
    print([find(points, 1), find(points, 5)])
    print(repr(find(points, 1)), str(find(points, 1)))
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

    # V gives a name the type of its first value, which the annotation may allow to be None
    flag: bool | None = True
    point: Point | None = Point(5, 6)
    tag: Tag | None = Tag("c")
    print(flag, str(flag), point, str(point), f"{tag}", [tag], "%s %r" % (flag, point), (flag, 2.5))

    halves: list[int | None] = [half(n) for n in range(4)]
    for h in halves:
        print(h, end=" ")
    print()
    for i, h in enumerate(halves):
        print(f"{i}:{h}", end=" ")
    print()
    print([str(h) for h in halves], halves[1], halves[2])
    sizes: dict[str, int | None] = {}
    sizes["a"] = 1
    sizes["b"] = None
    for key, size in sizes.items():
        print(key, size)
    print(sizes, later(1), later(0))
    if (found := half(5)) is not None:
        print("even", found)
    else:
        print("odd", found)
    print(later(1), later(0), (later(1), 2.5), {"k": half(2)})
    print("%s and %r, %d" % (half(8), later(1), half(4)), "%r" % later(0), "%s" % (half(3),))
    print("{} or {n}".format(half(7), n=later(1)), "{}".format(shelf.label))


def later(n: int) -> str | None:
    return "set" if n else None


main()
