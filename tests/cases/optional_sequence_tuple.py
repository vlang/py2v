# A tuple of floats that may be None prints as a V list, so it is refused rather than shown.


def corner(n: int) -> tuple[float, float] | None:
    return (n / 2, 1.0) if n else None


print(corner(3))
