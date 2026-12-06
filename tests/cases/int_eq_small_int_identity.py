from typing import Any

def dyn(x: Any) -> Any:
    return x + 0

def same(a: Any, b: Any) -> bool:
    return a is b

if __name__ == "__main__":
    print(same(dyn(1), 1), same(dyn(1), True), same(dyn(1), 1.0))
    print(same(dyn(-5), -5), same(dyn(256), 256))
