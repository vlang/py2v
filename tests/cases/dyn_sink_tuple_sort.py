# Review of lane DYN-SINK, finding 4: a list of int tuples returned under a declared
# `list[tuple[int, int]]` stays master's `list[Any]` (it does not compile), because a V
# fixed-size array has no `<` for `.sort()`.


def pairs() -> list[tuple[int, int]]:
    out = []
    out.append((2, 3))
    out.append((1, 4))
    return out


items = pairs()
items.sort()
print(items)
