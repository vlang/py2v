# A tuple whose items may be None is not a tuple of ints: V holds it as Optionals, which it shows
# as `Option(1)`, so py2v refuses it rather than print one.


def half(n: int) -> int | None:
    return n // 2 if n % 2 == 0 else None


def halves() -> tuple[int | None, int | None]:
    return (half(2), half(3))


print(halves())
