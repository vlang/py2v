def any(_: list[int]) -> int:
    return 32


def len(_: set[int]) -> int:
    return 11


def sum(values: list[int]) -> int:
    return values[0] + 100


def list(_: list[int]) -> list[int]:
    return [42]


xs = [1, 2]
print([any(x + y for y in [1, 2]) for x in xs])
print([len({x + y for y in [1, 2]}) for x in xs])
print([list(x + y for y in [1, 2]) for x in xs])
print([sum([x + y for y in [1, 2]]) for x in xs])
