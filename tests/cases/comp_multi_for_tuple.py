def indexed(xs: list[int]) -> list[int]:
    return [i * v for i, v in enumerate(xs)]


def odd_positions(xs: list[str]) -> list[str]:
    return [v for i, v in enumerate(xs) if i % 2 == 1]


def zipped(a: list[int], b: list[int]) -> list[int]:
    return [x + y for x, y in zip(a, b)]


def items(d: dict[str, int]) -> list[str]:
    return [k + str(v) for k, v in d.items() if v > 1]


def average_mode(xs: list[int]) -> None:
    result: list[int] = []
    for x in xs:
        result.append(xs.count(x))
    y = max(result)
    print(sorted({xs[i] for i, value in enumerate(result) if value == y}))


def mixed(xs: list[int], t: list[int]) -> list[int]:
    return [i + v + w for i, v in enumerate(xs) for w in t]


def zipped_set(a: list[int], b: list[int]) -> None:
    print(sorted({x * y for x, y in zip(a, b)}))


def keys_set(d: dict[str, int]) -> None:
    print(sorted({k for k, v in d.items() if v > 1}))


zipped_set([1, 2, 3], [3, 2, 1])
keys_set({"a": 1, "b": 2, "c": 3})
print(indexed([5, 6, 7]))
print(odd_positions(["a", "b", "c", "d"]))
print(zipped([1, 2, 3], [10, 20, 30]))
print(items({"a": 1, "b": 2, "c": 3}))
average_mode([1, 2, 2, 3, 3])
print(mixed([5, 6], [1, 2]))
