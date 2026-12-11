def negative(rows: list[list[int]]) -> list[list[int]]:
    try:
        return [[row[pos] for pos in [-3]] for row in rows]
    except IndexError:
        return [[99]]


def positive(rows: list[list[int]]) -> list[list[int]]:
    try:
        return [[row[pos] for pos in [2]] for row in rows]
    except IndexError:
        return [[-1]]


def indirect(rows: list[list[int]]) -> list[list[int]]:
    return [[row[pos] for pos in [-3]] for row in rows]


print(negative([[10, 20]]))
print(positive([[10, 20]]))
try:
    print(indirect([[10, 20]]))
except IndexError:
    print([[77]])
