def all(xs: list[int]) -> bool:
    return False


def any(xs: list[int]) -> bool:
    return False


def chr(n: int) -> str:
    return "x" * n


print(all([1]), any([1]))
print("".join(chr(i) for i in [1, 2]), chr(2) + "y")
