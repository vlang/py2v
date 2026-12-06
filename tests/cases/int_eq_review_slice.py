from typing import Any

def same_prefix(a: list[Any], b: list[Any]) -> bool:
    return a[:1] == b[:1]

if __name__ == "__main__":
    print(same_prefix([1, 2], [1, 3]))
