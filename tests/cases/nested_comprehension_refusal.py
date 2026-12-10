# An enclosing closure cannot write back changes to a captured object.
xs = [1, 2]


class Log:
    def __init__(self) -> None:
        self.seen: list[int] = []

    def note(self, v: int) -> int:
        self.seen.append(v)
        return v


log = Log()
print([x for x in xs if all(log.note(x * 10 + d) < 30 for d in range(2))], log.seen)
