from dataclasses import dataclass
from typing import Any, Callable

@dataclass
class Box:
    x: Any

def make() -> int:
    return 1

def check(Box: Callable[[], int]) -> bool:
    return Box() == Box()

if __name__ == "__main__":
    print(check(make))
