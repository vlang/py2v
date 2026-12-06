from dataclasses import dataclass
from typing import Any

@dataclass
class Parent:
    value: Any

@dataclass
class Child(Parent):
    label: str

def dyn(x: Any) -> Any:
    return x + 3

if __name__ == "__main__":
    left = Child(dyn(2), "x")
    print(left == Child(5, "x"), left == Child(5, "y"))
