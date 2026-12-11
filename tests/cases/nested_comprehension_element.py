# An inner comprehension in the element of a comprehension reads the outer loop's name.
xs = [1, 2, 3]
ys = [2, 5, 9]
print([sum(x * d for d in range(4)) for x in xs])
print([min(abs(x - y) for y in ys) for x in xs])
print([max(x * y for y in ys) for x in xs])
print([int(all(x < y for y in ys)) for x in xs])
print([any(x * 3 > y for y in ys) for x in xs] == [True, True, True])
print([[x * d for d in range(3)] for x in xs])
print([len({x % d for d in range(1, 6)}) for x in [4, 6, 9]])
print([",".join(str(x + y) for y in ys) for x in xs])
print([[i * n for i in range(n)] for n in xs])
print([sum(n - i for i in range(n)) for n in xs])
words = ["ab", "cde", "f"]
print([[c + w for c in w] for w in words])
print([sum(1 for c in w if c != w[0]) for w in words])
counts = {"a": 1, "b": 5}
print([sum(v * m for k, v in counts.items()) for m in xs])
print([[k for k, v in counts.items() if v > m] for m in [0, 2]])


def identity(n: int) -> list[list[int]]:
    return [[int(row == column) for column in range(n)] for row in range(n)]


def transpose(m: list[list[int]]) -> list[list[int]]:
    return [[row[i] for row in m] for i in range(len(m[0]))]


def multiply(a: list[list[int]], b: list[list[int]]) -> list[list[int]]:
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))]
            for i in range(len(a))]


def shares(xs: list[int], ys: list[int]) -> list[float]:
    return [x / (1 + len([y for y in ys if y > x])) for x in xs]


def halves(xs: list[int]) -> list[list[float]]:
    return [[x / d for d in range(1, 3)] for x in xs]


def main() -> None:
    print(identity(3))
    print(transpose([[1, 2, 3], [4, 5, 6]]))
    print(multiply([[1, 2], [3, 4]], [[1, 2], [3, 4]]))
    print(shares([1, 4, 9], [2, 5, 9]))
    print(halves([1, 3]))


if __name__ == "__main__":
    main()
