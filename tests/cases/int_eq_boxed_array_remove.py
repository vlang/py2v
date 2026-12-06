from typing import Any


def dyn(x: Any) -> Any:
    return x + 3


def check(values: list[Any]) -> None:
    values.remove(5)
    print(len(values), 7 in values)


if __name__ == "__main__":
    values: list[Any] = [dyn(2), 7]
    check(values)
