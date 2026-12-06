from typing import Any

def dyn(x: Any) -> Any:
    return x + 3

def search(values: list[Any]) -> None:
    print(values.count(5), values.count(99))

if __name__ == "__main__":
    search([dyn(2), 5, 9])
