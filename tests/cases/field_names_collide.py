class Pair:
    def __init__(self, a: int, b: int) -> None:
        self.N = a
        self.n = b
        self.TYPE = "t"
        self.Match = a + b
        self.IN = [a, b]
        self.INIT = a * 10
        self.STR = "s"
        self.SET_X = 7
        self.polyA = [a]
        self.len_A = 1
        self._MAX = 9
        self.rowCount = 2
        self.row_count = 3

    def show(self) -> str:
        return f"{self.N} {self.n} {self.TYPE} {self.Match} {self.IN}"

    def __str__(self) -> str:
        return f"Pair({self.N}, {self.n}, {self.STR})"


p = Pair(1, 2)
print(p.show(), p)
print(p.INIT, p.STR, p.SET_X, p.polyA, p.len_A, p._MAX, p.rowCount, p.row_count)
p.n = 7
p.N += 5
print(p.N, p.n)
