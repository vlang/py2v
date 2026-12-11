N = 10


def total(n: int = N) -> int:
    s = 0
    for i in range(n):
        s += i
    return s


def twice(x: int) -> int:
    n = x * 2
    return n


print(total(), total(4), twice(5), N)
