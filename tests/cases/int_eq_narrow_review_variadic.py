from dataclasses import dataclass
from typing import Any

@dataclass
class Box:
    x: Any

def check(*args: Box) -> bool:
    return args == args

if __name__ == "__main__":
    print(check(Box(1), Box(2)))
