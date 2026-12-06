from dataclasses import dataclass
from typing import Any

@dataclass
class Node:
    value: Any
    next: "Node | None" = None

if __name__ == "__main__":
    print(Node(1) == Node(1), Node(1) == Node(2))
