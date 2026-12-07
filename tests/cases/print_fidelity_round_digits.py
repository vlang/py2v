# round(x, n) on a float rounds the exact binary value half to even and
# returns a float, for n zero, positive, negative or held in a variable.


def to_places(x: float, places: int) -> float:
    return round(x, places)


def zero_places(x: float) -> float:
    return round(x, 0)


values = [2.5, 3.5, -2.5, -0.4, 0.125, 2.675, 1.005, 1234.5, -1250.0, 0.0]
for v in values:
    print(v, round(v, 0), round(v, 2), round(v, 1), zero_places(v))
for places in [0, 1, 2, 3, -1, -2, -3]:
    print(places, to_places(1250.0, places), to_places(-2675.125, places), to_places(0.5, places))
print(round(values[5], 2) + 0.01, round(values[0], 0) * 2)
print(to_places(1e-20, 17), to_places(123.456, 400), to_places(5e300, -301))
print(to_places(float("inf"), 2), to_places(float("-inf"), -1), to_places(float("nan"), 3))
