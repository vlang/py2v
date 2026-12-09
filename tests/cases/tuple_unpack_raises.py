def checked(x: int) -> tuple[int, int]:
    if x < 0:
        raise ValueError("negative")
    return x, x + 1


def run(x: int) -> None:
    try:
        a, b = checked(x)
        print(a, b)
    except ValueError as e:
        print("caught", e)


def outer(x: int) -> None:
    try:
        total = inner(x)
        print(total)
    except ValueError as e:
        print("outer caught", e)


def inner(x: int) -> int:
    a, b = checked(x)
    return a + b


run(1)
run(-1)
outer(4)
outer(-2)
