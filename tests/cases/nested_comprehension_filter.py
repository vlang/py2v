# An inner generator in the filter of a comprehension reads the outer loop's name.
numbers = [n for n in range(2, 20) if all(n % d for d in range(2, n))]
print(numbers)
wanted = [2, 5, 9]
print([x for x in range(1, 8) if any(x == w for w in wanted)])
print([x for x in range(1, 8) if not any(x == w + 1 for w in wanted)])
print([x for x in [3, 7, 11] if min(abs(x - w) for w in wanted) < 2])
print([x for x in [3, 7, 11] if max(w - x for w in wanted) > 0])
print([x for x in [3, 7, 11] if sum(w for w in wanted if w < x) > 5])
print(len([x for x in [1, 2, 3, 4, 5] if any(x == w for w in wanted)]))


def primes(limit: int) -> list[int]:
    return [n for n in range(2, limit) if all(n % d != 0 for d in range(2, n))]


def keep(xs: list[int], ys: list[int]) -> list[int]:
    return [x for x in xs if all(x != y for y in ys) and x > 1]


def palindromes(words: list[str]) -> list[str]:
    return [w for w in words if all(w[i] == w[len(w) - 1 - i] for i in range(len(w)))]


def main() -> None:
    print(primes(30))
    print(keep([1, 2, 3, 4, 5], [2, 4]))
    print(palindromes(["apple", "bob", "kayak", "zed"]))
    print(len({x % 3 for x in [1, 2, 3, 4, 5] if any(x == 2 * y for y in [1, 2])}))


if __name__ == "__main__":
    main()
