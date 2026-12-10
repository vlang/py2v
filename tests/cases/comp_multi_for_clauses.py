def pairs(s: list[str], t: list[str]) -> list[str]:
    return [a + b for a in s for b in t]


def triples(xs: list[int], ys: list[int], zs: list[int]) -> list[int]:
    return [x * 100 + y * 10 + z for x in xs for y in ys for z in zs]


def filtered(xs: list[int], ys: list[int]) -> list[int]:
    return [x + y for x in xs if x > 1 for y in ys if y != x]


def flatten(rows: list[list[int]]) -> list[int]:
    return [v for row in rows for v in row if v % 2 == 1]


def products(xs: list[int], ys: list[int]) -> None:
    print(sorted({a * b for a in xs for b in ys}))


def unique_pairs(s: list[str], t: list[str]) -> int:
    return len({a + b for a in s for b in t if a != b})


print(pairs(["a", "b"], ["x", "y"]))
print(triples([1, 2], [3, 4], [5, 6]))
print(filtered([1, 2, 3], [2, 3]))
print(unique_pairs(["a", "b"], ["a", "b"]))
print(flatten([[1, 2, 3], [4, 5], [7]]))
products([1, 2, 3], [2, 3])
