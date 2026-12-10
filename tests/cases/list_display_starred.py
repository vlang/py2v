def singles() -> list[int]:
    values: list[int] = [*list(range(1, 6)), 25]
    return values


def framed(row: list[float]) -> list[float]:
    return [0.0, *row[::-1], 0.0]


def stamp(tag: str) -> list[str]:
    print("stamp", tag)
    return [tag]


first = [1, 2]
second = [5]
both = [*first, 3, *second, *first]
both[0] = 10
both.append(6)
print(first, second, both)
first.append(4)
print(first, both)
copied = [*first]
copied.append(0)
print(first, copied)
print(singles(), framed([1.5, 2.5]))
print([*stamp("a"), *stamp("b"), "c"])
doubled = [n * 2 for n in first]
print([*doubled, *(first + second)], [*first[1:], 7][::-1])
rows = [[1], [2, 3]]
print([*rows, [4]], [*rows[1:], *rows[:1]])
owner = ["o"]
alias = owner
alias.append("p")
print([*owner, "q", *alias], owner)
print(len([*first, *second]), max([*second, *first]), [*first, 0] == [1, 2, 4, 0])
print([*stamp("d"), *[t.upper() for t in stamp("e")]], [*stamp("f"), *owner])
