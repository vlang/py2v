from typing import Any


def check(items: list[Any]) -> None:
    def report() -> None:
        if (items := 7) > 0:
            print(items)

    report()
    print(5 in items)


if __name__ == "__main__":
    check([5])
