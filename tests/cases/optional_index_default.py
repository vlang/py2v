def find_last(values: list[int], target: int, right: int | None = None) -> int:
    if right is None:
        right = len(values) - 1
    if right < 0:
        return -1
    if values[right] == target:
        return right
    return find_last(values, target, right - 1)


def fallback() -> int:
    print("fallback")
    return 7


def choose(index: int | None = None) -> int:
    print("before")
    if index is None:
        index = fallback()
    return index


print(find_last([4, 5, 4], 4))
print(find_last([4, 5, 4], 4, 0))
print(find_last([4, 5, 4], 8, None))
print(choose(0))
print(choose())
