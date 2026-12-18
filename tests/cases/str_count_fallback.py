from math import *


class Tally:
    def __init__(self, base: int) -> None:
        self.base = base

    def count(self) -> int:
        return self.base + 1


class Span:
    def __init__(self, width: int) -> None:
        self.width = width

    def count(self, a: int, b: int) -> int:
        return self.width * a - b


def main() -> None:
    print("banana".count("an"))
    print("banana".count("a", 2, 5))
    print("café".count(""))
    print("ababa".count("aba"))
    print([1, 2, 1, 3].count(1))
    word = "café au lait"
    print(word.count("a", -6))
    print(word.count("a", None, 4))
    print(word.count("é", True))
    flag = True
    print("banana".count("a", flag), "banana".count("a", True if flag else False))
    print("aab".count("a", any([flag, False])), "aab".count("a", any([False, False])))
    empty = ""
    print(word.count(empty))
    print(Tally(4).count())
    print(Span(3).count(5, 2))
    tally = Tally(1)
    print(tally.count())
    print(floor(2.5))


if __name__ == "__main__":
    main()
