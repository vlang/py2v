# str() of a set that may be None would show a V list, so it is refused rather than shown.


def pair_of(n: int) -> set[int] | None:
    return {n, n + 1} if n else None


print(str(pair_of(1)))
