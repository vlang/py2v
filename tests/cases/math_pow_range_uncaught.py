import math


def power(x: float, y: float) -> float:
    return math.pow(x, y)


print(power(10.0, 308.0))
print(power(1e200, 2.0))
print("not reached")
