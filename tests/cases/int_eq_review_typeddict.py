from typing import Any, TypedDict

class Row(TypedDict):
    val: Any
    n: int

if __name__ == "__main__":
    a: Row = {"val": 5, "n": 1}
    b: Row = {"val": 5, "n": 1}
    print(a == b)
