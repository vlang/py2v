def outer() -> None:
    values = [(last := sum(x + y for y in range(2))) for x in range(3)]
    print(values, last)


def inner() -> None:
    values = [[(last := x + y) for y in range(2)] for x in range(3)]
    print(values, last)


outer()
inner()
