# A set that may be None in a list comprehension is held as a V array, which V shows as a list,
# so py2v refuses it rather than print one.


def f(n: int) -> set[int] | None:
    return {n, 2} if n > 0 else None


print([f(x) for x in range(-1, 2)])
