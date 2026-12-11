# Each loop's name means what it means in Python at every depth of nested comprehensions.
xs = [1, 2]
ys = [0, 2]
print([[x for x in range(3) if any(x == y for y in ys)] for x in xs])
print([[x for x in range(x + 2) if all(x != y for y in ys)] for x in xs])
print([[[a + b * 10 + c * 100 for c in range(2)] for b in range(2)] for a in range(2)])
print([[sum(a * b * c for c in range(3)) for b in range(3)] for a in range(3)])
print([[[a + c for c in range(2)] for b in range(2)] for a in range(2)])
print([[it * d for d in ys] for it in xs], [it for it in xs if any(it == d for d in ys)])
print(sum(sum(x * y for y in ys) for x in xs))
print(all(any(x < y for y in ys) for x in xs), any(all(x > y for y in ys) for x in xs))
print(min(sum(x * y for y in ys) for x in xs), max(x for x in xs if any(x > y for y in ys)))
print(list(x for x in xs if any(x == y for y in ys)))


class Grid:
    def __init__(self, n: int) -> None:
        self.n = n

    def rows(self) -> list[list[int]]:
        return [[r * self.n + c for c in range(self.n)] for r in range(self.n)]


class Log:
    def __init__(self) -> None:
        self.seen: list[int] = []

    def note(self, v: int) -> int:
        self.seen.append(v)
        return v

    def small(self, xs: list[int]) -> list[int]:
        return [x for x in xs if all(self.note(x * 10 + d) < 31 for d in range(2))]


def shifted(xs: list[int], k: int) -> list[list[int]]:
    base = 100
    return [[base + x * k + y for y in range(k)] for x in xs]


def per_step(xs: list[int], ys: list[int]) -> None:
    for k in range(1, 3):
        print([x for x in xs if any(x * k == y for y in ys)])
    step = 0
    while step < 2:
        print([sum(x * step + y for y in ys) for x in xs])
        step += 1


def main() -> None:
    per_step([1, 2, 3], [2, 4, 6])
    table = shifted([1, 2], 2)
    print(table, table == [[102, 103], [104, 105]], table[1][0], len(table))
    store = [Grid(3).rows(), table]
    print(store[0][2], store)
    log = Log()
    print(log.small([1, 2, 3]), log.seen)


if __name__ == "__main__":
    main()
