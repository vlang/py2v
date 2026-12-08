class Tally:
    def __init__(self) -> None:
        self.best = None
        self.total = None
        self.rounds = 0

    def record(self, score: int) -> None:
        if self.best is None or self.best < score:
            self.best = score
        if self.total is None:
            self.total = score
        else:
            self.total = self.total + score
        self.rounds += 1

    def ahead(self, score: int) -> bool:
        return score < self.best

    def summary(self) -> str:
        return f"best {self.best} of {self.rounds}"


t = Tally()
print(t.best, t.total)
for s in [3, 9, 4]:
    t.record(s)
print(t.best, t.total)
print(t.ahead(5), t.ahead(12))
print(t.summary())
t.total += 0.5
print(t.total)
