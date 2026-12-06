from typing import Any


def dyn(x: Any) -> Any:
    return x + 3


if __name__ == "__main__":
    values: list[Any] = [dyn(2), "a", "b"]
    try:
        values.remove("a")
    except ValueError:
        print("caught")
    print(len(values))
