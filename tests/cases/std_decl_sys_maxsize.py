import sys


def smallest(nums: list[int]) -> int:
    best = sys.maxsize
    for n in nums:
        if n < best:
            best = n
    return best


def largest(nums: list[int]) -> int:
    best = -sys.maxsize - 1
    for n in nums:
        best = max(best, n)
    return best


def main() -> None:
    print(smallest([3, 1, 2]), smallest([]) == sys.maxsize)
    print(largest([-5, -2]), largest([]))
    print(sys.maxsize, sys.maxsize // 2)


if __name__ == "__main__":
    main()
