from dataclasses import dataclass
from typing import Any

@dataclass
class Parent:
    value: Any

@dataclass(eq=False)
class Child(Parent):
    label: str

def dyn(x: Any) -> Any:
    return x + 3

if __name__ == "__main__":
    print(Child(dyn(2), "x") == Child(5, "y"))
