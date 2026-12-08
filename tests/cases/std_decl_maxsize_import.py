from sys import maxsize


def min_gap(values: list[int]) -> int:
    gap = -1
    for i in range(1, len(values)):
        d = values[i] - values[i - 1]
        if gap == -1 or d < gap:
            gap = d
    return gap if gap < maxsize else 0


if __name__ == "__main__":
    print(min_gap([1, 4, 6, 10]))
    print(min_gap([7]) != maxsize, maxsize - 1 > 0, -maxsize - 1 < 0)
