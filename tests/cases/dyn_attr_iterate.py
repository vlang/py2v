class Flags:
    def __init__(self, n: int) -> None:
        self.flag = [0] * n
        self.flag[0] = True

    def lit(self) -> int:
        seen = 0
        for value in self.flag:
            if value:
                seen += 1
        return seen

    def below(self, bound: int) -> int:
        seen = 0
        for value in self.flag:
            if value != "x" and value < bound:
                seen += 1
        return seen

    def show(self) -> None:
        for value in self.flag:
            print(value)


f = Flags(4)
f.flag[2] = "x"
f.flag[3] = 7
print(f.lit(), f.below(5), len(f.flag))
f.show()
