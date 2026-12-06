from typing import Any, NamedTuple

class Pair(NamedTuple):
    a: Any
    b: int

if __name__ == "__main__":
    print(Pair(5, 1) == Pair(5, 1), Pair(5, 1) != Pair(5, 2))
