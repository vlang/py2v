class Bag:
    def __init__(self, items: list[int]) -> None:
        self.items = items

    def union(self, other: "Bag") -> "Bag":
        return Bag(self.items + other.items)


def show(values: set[int]) -> list[int]:
    return sorted(values)


def show_text(values: set[str]) -> list[str]:
    return sorted(values)


def tagged(label: str, values: set[int]) -> set[int]:
    print(label)
    return values


def right() -> list[int]:
    print("right")
    return [1]


def main() -> None:
    a: set[int] = {1, 2, 3, 4}
    b: set[int] = {3, 4, 5, 6}
    empty: set[int] = a.difference(a)
    far: set[int] = {10, 20}
    print(show(a.union(b)))
    print(show(a.intersection(b)))
    print(show(a.difference(b)))
    print(show(b.difference(a)))
    print(show(a.symmetric_difference(b)))
    print(show(a.union([7, 8, 1])))
    print(show(a.intersection([4, 1, 9])))
    print(show(a.difference(empty)))
    print(show(empty.union(far)))
    print(show(empty.intersection(a)))
    print(show(a.symmetric_difference(a)))
    assert a.issubset(a)
    assert a.issuperset(a)
    assert not a.isdisjoint(a)
    assert not a.issubset(b)
    assert a.issuperset({1, 2})
    assert a.isdisjoint(far)
    assert empty.issubset(a)
    assert not empty.issuperset(a)
    assert empty.isdisjoint(empty)
    assert {1, 2}.issubset(a)
    assert a.issubset([1, 2, 3, 4, 5])
    print(show(a), show(b))
    print(tagged("left", a).issuperset(tagged("right", {1})))
    print(tagged("left", a).issuperset([x for x in right() if x > 0]))
    print(show(tagged("left", a).union([x for x in right() if x > 0])))
    print(show(tagged("left", a).intersection([x for x in right() if x > 0])))
    print(show(tagged("left", a).difference([x for x in right() if x > 0])))
    print(show(tagged("left", a).symmetric_difference([x for x in right() if x > 0])))
    print(show(tagged("left", a).union(right())))
    print(tagged("left", a) == {x for x in right() if x > 0})
    assert a.union(b) == b.union(a)
    assert a.union(b) != a.difference(b)
    print(sorted(a.intersection(b)))
    words: set[str] = {"red", "green", "blue"}
    warm: set[str] = {"red", "orange"}
    print(show_text(words.union(warm)))
    print(show_text(words.intersection(warm)))
    print(show_text(words.difference(warm)))
    print(show_text(words.symmetric_difference(warm)))
    assert not words.issubset(warm)
    assert words.issuperset({"red"})
    assert words.isdisjoint({"pink"})
    print(show_text(words), show_text(warm))
    joined = Bag([1, 2]).union(Bag([2, 3]))
    print(joined.items)


main()
