class Base:
    def ratio(self) -> float:
        return 1.5

    def items(self) -> list[int]:
        return [3, 1, 2]


class Child(Base):
    pass


if __name__ == "__main__":
    c = Child()
    r = c.ratio()
    xs = c.items()
    print(r / 2, r == 1.5, sorted(xs), sum(xs), xs == [3, 1, 2])
