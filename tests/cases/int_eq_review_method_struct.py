from dataclasses import dataclass
from typing import Any

@dataclass
class Item:
    x: int

class Typed:
    def get(self) -> Item:
        return Item(5)

class Dyn:
    def get(self) -> Any:
        return 1

if __name__ == "__main__":
    t = Typed()
    print(t.get() == Item(5))
