def first(values: list[int]) -> int:
    return values.pop(0)


def safe_first(values: list[int]) -> int:
    try:
        return first(values)
    except IndexError as error:
        print("caught", error)
        return -1


def take(values: list[int], index: int) -> int:
    try:
        item = values.pop(index)
    except IndexError as error:
        print("caught", error)
        return -1
    return item


def top(stack: list[str]) -> str:
    try:
        return stack.pop()
    except IndexError:
        return "empty"


nothing: list[int] = []
print(safe_first(nothing))
print(safe_first([7, 8]))
print(take([1, 2, 3], 5))
print(take([1, 2, 3], -4))
print(take([1, 2, 3], -3))
print(take(nothing, 0))
no_words: list[str] = []
print(top(no_words), top(["x", "y"]))
