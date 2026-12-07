# round() with one argument returns an int, also from a function annotated
# `-> float`: an annotation does not convert the value.


def molarity_to_normality(nfactor: int, moles: float, volume: float) -> float:
    return round(float(moles / volume) * nfactor)


def moles_to_pressure(volume: float, moles: float, temperature: float) -> float:
    return round(float((moles * 0.0821 * temperature) / (volume)))


def nearest(x: float) -> float:
    """Round to the nearest integer, ties to even."""
    return round(x)


def as_int(x: float) -> int:
    return round(x)


def plain(x: float):
    return round(x)


print(molarity_to_normality(2, 3.1, 0.31))
print(molarity_to_normality(4, 11.4, 5.7))
print(moles_to_pressure(0.82, 3, 300), moles_to_pressure(8.2, 5, 200))
print(nearest(2.5), nearest(3.5), nearest(-2.5), nearest(-0.5))
print(as_int(4.5), as_int(-4.5), plain(5.5), plain(-5.5))
value = nearest(6.5)
print(value, value * 2, value / 4)
print(f"{nearest(7.5)} {str(nearest(8.5))}")
print(round(2.5), round(-3.5), round(0.5) + 1)
