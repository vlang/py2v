# Review of lane DYN-SINK, finding 1: a list of int tuples returned under a declared
# `list[tuple[int, int]]` stays master's `list[Any]` (it does not compile), because a V
# fixed-size array does not compare equal to a list display of tuples.


def pairs() -> list[tuple[int, int]]:
    out = []
    out.append((2, 3))
    out.append((1, 4))
    return out


print(pairs() == [(2, 3), (1, 4)])
print(pairs() == [[2, 3], [1, 4]])
