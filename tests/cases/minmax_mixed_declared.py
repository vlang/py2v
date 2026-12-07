def two() -> int:
    return 2


def half() -> float:
    return 0.5


def pair(a: int, b: float) -> None:
    print(max(a, b), min(a, b), max(b, a), min(b, a))


count: int = 3
ratio: float = 2.5
print(max(two(), 2.25), min(two(), 1.75))
print(max(two(), half()), min(half(), two()))
print(max(count, ratio), min(count, ratio), max(ratio, count), min(ratio, count))
pair(4, 4.5)
pair(-1, -1.5)
pair(2, 2.0)
pair(-3, 0.25)
