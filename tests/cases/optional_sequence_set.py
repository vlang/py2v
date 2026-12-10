# A set that may be None prints as a V list, so it is refused rather than shown.


def pair_of(n: int) -> set[int] | None:
    return {n, n + 1} if n else None


print(pair_of(1))
