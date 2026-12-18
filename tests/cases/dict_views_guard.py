# Map views lower to V's map methods; a user class keeps its own keys,
# values and items methods with their positional arguments.


class Shelf:
    def __init__(self, name: str) -> None:
        self.name = name

    def keys(self, tag: str) -> str:
        return self.name + ":" + tag

    def values(self, n: int) -> list[int]:
        return [i * 2 for i in range(n)]

    def items(self, a: int, b: int) -> int:
        return a * 10 + b


def main() -> None:
    d: dict[str, int] = {"a": 1, "b": 2, "c": 3}
    print(list(d.keys()))
    print(list(d.values()))
    for k, v in d.items():
        print(k, v)
    total = 0
    for v in d.values():
        total += v
    print(total)
    shelf = Shelf("s")
    print(shelf.keys("x"))
    print(shelf.values(3))
    print(shelf.items(4, 2))


if __name__ == "__main__":
    main()
