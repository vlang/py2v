# A comprehension over enumerate() whose element type is not inferred, or that
# is not the first thing its statement runs, is said over an index.
def weighted(digits: list[int]) -> int:
    return sum(d ** (i + 1) for i, d in enumerate(digits))


def shifted(xs: list[int]) -> list[int]:
    return [x ** i for i, x in enumerate(xs, 2) if i % 2 == 0 or x > 3]


print(weighted([8, 9]))
print(weighted([]))
print(shifted([1, 5, 2, 7]))

i = 99
values = [2, 3, 5]
print([v ** i for i, v in enumerate(values)])
print([v ** i for i, v in enumerate(values, 1)])
print(min(v ** i - i for i, v in enumerate(values)), max(v ** i for i, v in enumerate(values)))
print(any(v ** i > 20 for i, v in enumerate(values)), all(v ** i > 1 for i, v in enumerate(values)))
print("-".join(str(v ** i) for i, v in enumerate(values)))
print(list(v ** i for i, v in enumerate(values)), tuple(v * i for i, v in enumerate(values)))
print(i)
