def pick(items: list, index: int) -> int:
    pivot = items[index]
    return pivot


def largest(row: list) -> int:
    best = row[1]
    for position in range(2, len(row)):
        if row[position] > best:
            best = row[position]
    return best


def label(items: list, index: int) -> str:
    return items[index]


mixed = [4, "eight", 15, 23]
print(pick(mixed, 2) + 1)
print(largest(["scores", 4, 23, 15]) - 1)
print(label(mixed, 1) + "!")
