# A list that may be None shows as Python shows it.


def evens(n: int) -> list[int] | None:
    return [i for i in range(0, n, 2)] if n else None


def show(items: list[int] | None) -> None:
    print(items, f"<{items}>", "%s" % items, "{}".format(items))
    print(str(items), repr(items))
    if items is not None:
        print(items, f"<{items}>")


show(evens(5))
show(None)
print(evens(3), evens(0), f"{evens(4)!r}", [evens(2), None])
