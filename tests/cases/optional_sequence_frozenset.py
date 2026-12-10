# A frozenset that may be None is a runtime value V shows as its own struct, so py2v refuses it
# rather than print one.


def pair(n: int) -> frozenset[int] | None:
    return frozenset([2, 3]) if n else None


print(pair(1), pair(0))
