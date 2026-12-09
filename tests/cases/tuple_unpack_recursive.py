def max_difference(a: list[int]) -> tuple[int, int]:
    if len(a) == 1:
        return a[0], a[0]
    first = a[: len(a) // 2]
    second = a[len(a) // 2 :]
    small1, big1 = max_difference(first)
    small2, big2 = max_difference(second)
    return min(small1, small2), max(big1, big2)


def fibonacci_pair(n: int) -> tuple[int, int]:
    def walk(step: int) -> tuple[int, int]:
        if step == 0:
            return 0, 1
        a, b = walk(step - 1)
        return b, a + b

    low, high = walk(n)
    return low, high


def main() -> None:
    small, big = max_difference([3, 9, 1, 7])
    print(small, big, big - small)
    x, y = fibonacci_pair(10)
    print(x, y)


main()
