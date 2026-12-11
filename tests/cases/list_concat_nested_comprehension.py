"""A concatenation whose part holds a comprehension inside another keeps master's emission:
the backend reads both loops' names as V's `it`, so the inner one would compute wrongly."""


def primes_below(n: int) -> list[int]:
    return [2] + [i for i in range(3, n, 2) if all(i % d for d in range(3, i, 2))]


print(primes_below(20))
evens = [2, 4]
print([*evens, sum(i for i in range(3, 20, 2) if all(i % d for d in range(3, i, 2)))])
