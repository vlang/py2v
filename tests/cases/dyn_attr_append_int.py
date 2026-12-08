def evens(items: list) -> list[int]:
    out: list[int] = []
    for position in range(1, len(items), 2):
        if items[position] % 2 == 0:
            out.append(items[position])
    return out


def words(items: list) -> list[str]:
    out: list[str] = []
    for position in range(0, len(items), 2):
        word = items[position]
        out.append(word)
    return out


table = ["a", 1, "b", 2, "c", 4]
print(evens(table))
print(words(table))
print(sum(evens(table)) + 1)
print("-".join(words(table)))
