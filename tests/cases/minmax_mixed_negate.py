def neg(a: int, b: float) -> None:
    print(-max(a, b), -min(b, a))


neg(4, 3.5)
neg(0, -0.0)
a: int = 4
b: float = 3.5
print(-max(a, b))
