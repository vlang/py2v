def clamp(x: float) -> float:
    return max(0, min(1, x))


def report(a: int, b: float) -> None:
    m = max(a, b)
    print(m, m + 1, m * 2, m - 1, m / 2)
    print(m > 3, m < 4.25, m == 4)


print(clamp(0.5), clamp(-2.0), clamp(3.5))
report(4, 4.5)
report(4, 3.5)
total = max(2, 1.5) + max(1, 0.25)
print(total)
print(f"{max(3, 2.5)} {min(3, 2.5)}")
