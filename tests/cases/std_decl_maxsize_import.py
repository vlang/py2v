from sys import maxsize


def min_gap(values: list[int]) -> int:
    gap = maxsize
    for i in range(1, len(values)):
        gap = min(gap, values[i] - values[i - 1])
    return gap


if __name__ == "__main__":
    print(min_gap([1, 4, 6, 10]))
    print(min_gap([7]) == maxsize, maxsize - 1)
