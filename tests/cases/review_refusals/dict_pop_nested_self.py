class Inner:
    def __init__(self) -> None:
        self.data: dict[str, int] = {"a": 1}


class Outer:
    def __init__(self) -> None:
        self.store = Inner()

    def drop_nested(self) -> int:
        return self.store.data.pop("a")


print(Outer().drop_nested())
