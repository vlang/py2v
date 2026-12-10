def checked(x: int) -> int:
    if x < 0:
        raise ValueError("negative")
    return x


def consume(xs: list[int]) -> list[int]:
    try:
        return [x for x in xs if any(checked(x + y) for y in [0, 1])]
    except ValueError:
        return [99]


print(consume([-1, 2]))
