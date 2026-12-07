# Review of lane DYN-SINK, finding 5 (found while checking the review's repair): a list
# of int tuples returned under a declared `list[tuple[int, int]]` stays master's `list[Any]`
# (it does not compile), because a V fixed-size array copied by `list()` prints as a list.


def pairs() -> list[tuple[int, int]]:
    out = []
    out.append((2, 3))
    out.append((1, 4))
    return out


print(list(pairs()))
