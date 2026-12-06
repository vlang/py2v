from typing import Any


def dyn(x: Any) -> Any:
    return x + 3


def pair(x: Any) -> list[Any]:
    return [x, 9]


def check(a: list[Any], b: list[Any]) -> None:
    print(a == b, a != b, a == [5, 9], a != [5, 9])


if __name__ == "__main__":
    check(pair(dyn(2)), pair(5))
