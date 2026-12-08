def left() -> list[int]:
    print("L")
    return [1]


def right() -> int:
    print("R")
    return 2


def middle(tag: str) -> list[int]:
    print(tag)
    return [3]


print([*left(), right()])
print([right(), *left(), *middle("M")])
