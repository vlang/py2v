from typing import Any


def check(items: list[Any]) -> None:
    def report(items: int) -> None:
        print(items)

    report(7)
    print(5 in items)


if __name__ == "__main__":
    check([5])
