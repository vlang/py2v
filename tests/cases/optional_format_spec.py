# Python formats the value an Optional holds by a format spec, and V its own `Option(...)` text, so
# py2v refuses a spec for a value V holds as an Optional.


def f(n: int) -> int | None:
    return n if n > 0 else None


print(f"<{f(3):>8}>")
