class P:
    def __init__(self, s: str):
        self.s = s

    def __repr__(self) -> str:
        return f"P({self.s!r})"


print(P("a'b"))
