def power(a: float, b: float) -> float:
    return a ** b


print(power(10.0, 308.0))
print(power(1e200, 2.0))
print("not reached")
