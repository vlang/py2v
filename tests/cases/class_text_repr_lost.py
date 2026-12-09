"""A __repr__ whose text py2v would write without a conversion or format spec it asks for."""


class Quoted:
    def __init__(self, s: str) -> None:
        self.s = s

    def __repr__(self) -> str:
        return "Quoted(%r)" % self.s


class Child(Quoted):
    pass


class Padded:
    def __init__(self, s: str, width: int, code: int) -> None:
        self.s = s
        self.width = width
        self.code = code

    def __repr__(self) -> str:
        return f"[{self.s!s:>6}] [{self.s:>{self.width}}] [{self.code:c}]"


if __name__ == "__main__":
    print(Child("a"))
    print(Quoted("b"))
    print(Padded("c", 4, 65))
