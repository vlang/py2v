def hi(a: int, b: float) -> None:
    print(max(a, b) % 3, max(a, b) // 3)


def lo(a: int, b: float) -> None:
    print(min(a, b) % 3, min(a, b) // 3)


hi(7, 2.5)
lo(-7, 2.5)
a: int = 4
b: float = 3.5
print(max(a, b) % 2, max(a, b) // 2)
