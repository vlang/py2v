class Base:
    ROWS = 2

    def rows(self) -> int:
        return self.ROWS * 10


class Over(Base):
    ROWS = 7


print(Base().rows(), Over().rows())
