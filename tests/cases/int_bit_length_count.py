class Bits:
    """A user type whose methods share their names with the int methods."""

    def __init__(self, v: int) -> None:
        self.v = v

    def bit_length(self) -> int:
        return self.v * 10

    def bit_count(self) -> int:
        return self.v.bit_count() + 100


class MoreBits(Bits):
    pass


def measure(n: int) -> str:
    return f"{n} {n.bit_length()} {n.bit_count()}"


values = [0, 1, 2, 3, 7, 8, 42, 255, -1, -2, -7, -42, -256, -(1 << 60)]
total = 0
for n in values:
    print(measure(n))
    total += n.bit_length() + n.bit_count()
print("total", total)
print((-42).bit_length(), (-7).bit_count(), (255).bit_count())
print(True.bit_length(), True.bit_count(), False.bit_length(), False.bit_count())
flag = len(values) > 3
print(flag.bit_length(), flag.bit_count())
print((7).bit_count() / 2, (7).bit_length() / 2)
n7 = 7
print(n7.bit_count() / 2, n7.bit_length() / 2)
print(True.bit_count() / 2)
b = Bits(7)
print(b.bit_length(), b.bit_count(), b.v.bit_length())
m = MoreBits(7)
print(m.bit_count() / 2, m.bit_length() / 2)
