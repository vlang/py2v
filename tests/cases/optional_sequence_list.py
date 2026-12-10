# A list that may be None shows as Python shows it.


def evens(n: int) -> list[int] | None:
    return [i for i in range(0, n, 2)] if n else None


print(evens(3), evens(0), f"{evens(4)!r}", [evens(2), None])
