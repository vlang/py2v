class Base:
    def items(self) -> list[int]:
        return [3, 1, 2]


class Mid(Base):
    pass


class Leaf(Mid):
    def extra(self) -> float:
        return 0.5


if __name__ == "__main__":
    leaf = Leaf()
    xs = leaf.items()
    print(sorted(xs), sum(xs), leaf.extra() * 2)
