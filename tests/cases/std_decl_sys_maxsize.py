import sys


def within_limits(nums: list[int]) -> int:
    count = 0
    for n in nums:
        if n < sys.maxsize and n > -sys.maxsize - 1:
            count += 1
    return count


def main() -> None:
    print(within_limits([3, 1, 2]), 5 == sys.maxsize, sys.maxsize > 4611686018427387904)
    print(sys.maxsize - 1 > 0, -sys.maxsize < 0, 9223372036854775806 == sys.maxsize - 1)


if __name__ == "__main__":
    main()
