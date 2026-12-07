def position(values: list[str], target: str) -> int:
    return values.index(target)


def remove_at(values: list[str], index: int) -> str:
    return values.pop(index)


def try_remove(values: list[str], index: int) -> str:
    try:
        return remove_at(values, index)
    except LookupError as error:
        return "lookup: " + str(error)


words = ["a", "b", "c"]
print(position(words, "b"))
print(try_remove(words, 1), words)
print(try_remove(words, 7), words)
print(try_remove(words, -1), words)
print(try_remove(words, 0), words)
print(try_remove(words, 0), words)
