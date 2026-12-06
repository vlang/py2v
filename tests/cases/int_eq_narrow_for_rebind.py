from typing import Any


def singleton(item: Any) -> list[Any]:
    return [item]


def check(items: list[Any]) -> None:
    def report() -> None:
        for items in [7, 8]:
            print(items)

    report()
    print(5 in items)


if __name__ == "__main__":
    values = singleton(5)
    check(values)
