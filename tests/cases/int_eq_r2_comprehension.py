from typing import Any

def check(x: Any, rows: list[list[int]]) -> None:
    ys = [x == [1, 2] for x in rows]
    print(ys[0], ys[1])

if __name__ == "__main__":
    check(0, [[1, 2], [3, 4]])
