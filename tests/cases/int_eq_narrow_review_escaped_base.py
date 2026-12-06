from dataclasses import dataclass
from typing import Any

@dataclass
class Base:
    _x: Any
    def x_(self) -> Any:
        return self._x

@dataclass
class Sub(Base):
    y: int

if __name__ == "__main__":
    print(Sub(1, 2) == Sub(1, 2))
