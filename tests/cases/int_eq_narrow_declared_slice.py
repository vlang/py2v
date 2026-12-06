from typing import Any


def add_three(value: Any) -> Any:
    return value + 3


def same_prefix(left: list[Any], right: list[Any]) -> bool:
    return left[:1] == right[:1]


if __name__ == "__main__":
    print(same_prefix([add_three(2), 9], [5, 7]))
