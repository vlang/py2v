from typing import Any


def add_three(value: Any) -> Any:
    return value + 3


def check(value: Any) -> None:
    items: list[Any] = []
    items.append(value)
    print(5 in items)


if __name__ == "__main__":
    check(add_three(2))
