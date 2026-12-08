def show(a: int, b: float) -> None:
    print(f"{max(a, b):.2f} {min(a, b):.2f} {max(a, b):08.3f} {min(a, b):+.1e}")


show(4, 3.5)
show(4, 4.5)
count: int = 4
ratio: float = 3.5
print(f"{max(count, ratio):.2f}", f"{max(count, ratio):>5}", f"{min(count, ratio):.3f}")
