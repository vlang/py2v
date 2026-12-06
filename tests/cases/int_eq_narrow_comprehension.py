from typing import Any

def get_rows() -> list[list[int]]:
    return [[1, 2], [3, 4]]

def check(x: Any) -> None:
    ys = {x[0]: x == [1, 2] for x in get_rows()}
    print(ys[1], ys[3])

if __name__ == "__main__":
    check(0)
