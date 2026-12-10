# Under its None test V reads a name as its value, which a format spec formats as Python does.


def f(n: int) -> int | None:
    return n if n > 0 else None


x = f(3)
if x is not None:
    print(f"<{x:>8}>")


def show(y: int | None) -> None:
    if y is not None:
        print(f"<{y:>8}>")


show(f(4))
