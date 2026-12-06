from typing import Any, TypedDict

class BaseRow(TypedDict):
    val: Any

class SubRow(BaseRow):
    n: int

if __name__ == "__main__":
    a: SubRow = {"val": 5, "n": 1}
    b: SubRow = {"val": 5, "n": 1}
    print(a == b)
