from typing import Any


class Other:
    data: list[int]

    def __init__(self, data: list[int]):
        self.data = data


class Own:
    data: Any

    def __init__(self, value: Any):
        self.data = value

    def check(self) -> None:
        rows = [Other([1, 2])]
        matches = [self.data == [1, 2] for self in rows]
        print("match" if matches[0] else "miss")


if __name__ == "__main__":
    Own(3).check()
