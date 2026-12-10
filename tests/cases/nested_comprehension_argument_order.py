def seen(x: int) -> int:
    print(x)
    return x


def pair(x: int, y: int) -> int:
    return x + y


print([pair(seen(x), sum(seen(x * 10 + y) for y in range(2))) for x in range(3)])
