from typing import Any

def dyn(x: Any) -> Any:
    return x + 3

def check(x: Any, y: Any, z: Any) -> bool:
    return x == y != z

if __name__ == "__main__":
    print(check(dyn(2), 5, 6), check(dyn(2), 5, 5))
