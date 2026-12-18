class Tally:
    def __init__(self) -> None:
        self.counts: dict[str, int] = {}

    def fromkeys(self, keys: list[str], value: int) -> int:
        for key in keys:
            self.counts[key] = value
        return len(self.counts)


def word_counts(words: list[str]) -> dict[str, int]:
    seen = dict.fromkeys(words, 0)
    for word in words:
        seen[word] += 1
    return seen


def choose(flag: bool) -> dict[str, str]:
    keys = ["a", "b"]
    return dict.fromkeys(keys, "on" if flag else "off")


def main() -> None:
    d = dict.fromkeys(["a", "b", "a"], 0)
    d["a"] += 5
    print(d)
    flags = dict.fromkeys([1, 2, 3], False)
    flags[2] = True
    print(flags)
    keys = ["x1", "x2"]
    labels = dict.fromkeys(keys, "x")
    print(labels)
    print(len(labels))
    empty: list[str] = []
    print(dict.fromkeys(empty, 1.5))
    print(word_counts(["p", "q", "p"]))
    print(choose(True), choose(False))
    print(dict.fromkeys([7], True))
    tally = Tally()
    print(tally.fromkeys(["m", "n"], 3))
    print(tally.counts)


main()
