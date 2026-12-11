from math import pow


def power(x: float, y: float) -> float:
    return pow(x, y)


print(pow(2, 3), pow(2.0, -1), pow(4, 0.5), power(9.0, 0.5))
print(power(0.0, -1.0))
