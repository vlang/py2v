class Store:
    def __init__(self) -> None:
        self.data: dict[str, int] = {"x": 1, "y": 2}

    def take(self, k: str) -> int:
        return self.data.pop(k)


class Shelf:
    def __init__(self) -> None:
        self.label = "shelf"

    def pop(self, key: str) -> str:
        return self.label + ":" + key


def take(d: dict[str, int], k: str) -> int:
    return d.pop(k)


def main() -> None:
    counts: dict[str, int] = {"a": 1, "b": 2, "c": 3}
    key = "a"
    first = counts.pop(key)
    print(first, len(counts), key in counts)
    print(counts.pop("b", 99), counts.pop("zz", 99), len(counts), "b" in counts)
    names: dict[str, str] = {"k": "v"}
    print(names.pop("k", "none"), names.pop("k", "none"), len(names))
    names["q"] = "w"
    names.pop("q", None)
    print(len(names), "q" in names)
    opt_counts: dict[str, int] = {"a": 1}
    got_opt = opt_counts.pop("a", None)
    print(got_opt, opt_counts.pop("b", None), len(opt_counts))
    print(take(counts, "c"), len(counts), counts)
    store = Store()
    print(store.take("x"), len(store.data), "x" in store.data)
    print(Shelf().pop("key"))


main()
