import math


def measure(a: int, b: float) -> None:
    print(math.sqrt(max(a, b)), math.floor(min(a, b)), math.ceil(max(a, b)), math.trunc(min(a, b)))
    print(math.sin(max(a, b)), math.exp(min(a, b)))
    print(round(max(a, b)), round(min(a, b)))


measure(4, 3.5)
measure(2, 2.5)
