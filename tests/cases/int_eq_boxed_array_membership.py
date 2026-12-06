from typing import Any

def dyn(x: Any) -> Any:
    return x + 3

def search(values: list[Any]) -> None:
    print(5 in values, 5 not in values, 99 not in values)

if __name__ == "__main__":
    search([dyn(2), 9])
