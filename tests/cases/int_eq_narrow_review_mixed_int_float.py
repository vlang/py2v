from typing import Any

def check(xs: list[Any]) -> bool:
    return xs == [1, 2.5]

if __name__ == "__main__":
    xs: list[Any] = []
    xs.append(1)
    xs.append(2.5)
    print(check(xs))
