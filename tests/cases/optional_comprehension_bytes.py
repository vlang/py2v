# Bytes that may be None in a list comprehension have no helper's text: V shows them as a list of
# Optionals, so py2v refuses them rather than print one.


def f(n: int) -> bytes | None:
    return b"ab" if n > 0 else None


print([f(x) for x in range(-1, 2)])
