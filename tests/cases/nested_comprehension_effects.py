# Calls in both the filter and the element of a nesting run in Python's order.
def g(a: int, b: int) -> int:
    print("g", a, b)
    return a + b


def main() -> None:
    xs = [1, 2]
    ys = [0, 1]
    print([sum(g(x, y) for y in ys) for x in xs if all(g(x, y) > 0 for y in ys)])
    print([x for x in xs if any(g(x, y) > 2 for y in ys)])
    print([x for x in xs if any(g(x, y) > 0 for y in range(3) if y < 2)])
    print([int(all(g(x, y) < 2 for y in range(3))) for x in xs])
    print([int(any(x == d or 12 // (d - 2) > 0 for d in [x, 2])) for x in xs])


class Watch:
    def note(self, value: int) -> int:
        print("note", value)
        return value


def watch() -> None:
    w = Watch()
    print([w.note(x) for x in [1, 2] if sum([w.note(x + y) for y in [10]]) > 0])


if __name__ == "__main__":
    main()
    watch()
