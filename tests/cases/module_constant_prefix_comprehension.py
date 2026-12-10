"""A builtin call above a module comprehension that Python rejects (`chr(-1)` raises
ValueError) keeps the comprehension a local of main."""
PREFIX = chr(-1)
A = [n * n for n in range(5)]


def f(i: int) -> int:
    return A[i]


print(f(3))
