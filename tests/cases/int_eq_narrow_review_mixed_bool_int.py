from typing import Any

def check(xs: list[Any]) -> bool:
    return xs == [True, 2]

if __name__ == "__main__":
    xs: list[Any] = []
    xs.append(True)
    xs.append(2)
    print(check(xs))
