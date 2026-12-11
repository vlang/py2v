# N is not a single literal, so the read in grow cannot be inlined: it is refused.
N = len("0123456789")


def grow(n: int) -> int:
    return n + N


print(grow(1))
