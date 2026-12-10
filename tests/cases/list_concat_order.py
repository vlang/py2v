def stamp(tag: str) -> list[int]:
    print(tag)
    return [len(tag)]


def item(tag: str) -> int:
    print(tag)
    return len(tag) * 10


def rows(tag: str) -> list[list[int]]:
    print(tag)
    return [[len(tag)]]


print(stamp("a") + [item("bb")])
print(stamp("a") + [item("bb") for _ in range(2)])
print(stamp("a") + [item("bb")] * 2)
print([item("a")] + stamp("bb") + [item("ccc")])
print(rows("a") + [stamp("bb")])
values = [1, 2]
print(values + [item("e")], [item("f")] + values, stamp("g") + values[1:])
total = stamp("h") + stamp("ii")
total += [item("jjj")]
print(total, [len(total)] + total[:1])
