# round(n, k) on an int returns an int: n itself for k >= 0, and n rounded
# half to even to a multiple of 10 ** -k for k < 0.


def keep(n: int) -> int:
    return round(n, 2)


def tens(n: int, k: int) -> int:
    return round(n, k)


print(keep(12), keep(-7))
for n in [15, 25, -25, 35, 149, 150, 250, -250, 0, 7]:
    print(n, tens(n, -1), tens(n, -2), tens(n, 0), tens(n, 3))
count = 1234
print(round(count, 1), round(count, -2), round(count, -2) + 1)
print(tens(1500000000, -9), tens(-1250000000, -8), tens(-8, -19), tens(9, -40))
