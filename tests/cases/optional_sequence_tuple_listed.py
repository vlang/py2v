# A tuple of an int and a str that may be None, held by a list display: V shows the runtime values
# it holds as a list, so py2v refuses it rather than print one.


def pair(n: int) -> tuple[int, str] | None:
    return (2, "z") if n else None


print([pair(1), pair(0)])
