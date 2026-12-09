"""A __repr__ whose f-string conversions and format specs py2v writes as Python does."""


class Money:
    def __init__(self, cents: int, rate: float, name: str, ok: bool) -> None:
        self.cents = cents
        self.rate = rate
        self.name = name
        self.ok = ok

    def __repr__(self) -> str:
        return (f"${self.cents // 100}.{self.cents % 100:02d} {self.rate:.3f} [{self.name:>6}]"
                f" {self.cents:,} {self.rate:8.2e} {self.cents:} {self.cents:x}"
                f" {self.cents!r} {self.rate!r} {self.ok!r} {self.cents!a} {self.name!s}")


class Count:
    def __init__(self, n: int) -> None:
        self.n = n

    def __repr__(self) -> str:
        return "Count(%r, %d, %5s|)" % (self.n, self.n, "ab")


class Tally(Count):
    pass


if __name__ == "__main__":
    print(Money(1234, 0.5, "ab", True))
    print([Money(5, 1.25, "xyz", False)])
    print(Count(3), [Count(-4)])
    print(Tally(7))
