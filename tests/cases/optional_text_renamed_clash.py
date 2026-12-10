# A class with neither __str__ nor __repr__ has Python's default text, an object identity, even
# when V names it differently (`Box_1` beside `Box`); py2v refuses such an object rather than
# print a V struct.


class Box:
    def __init__(self, n: int) -> None:
        self.n = n

    def __str__(self) -> str:
        return f"Box {self.n}"


class _Box:
    def __init__(self, n: int) -> None:
        self.n = n


def get(n: int) -> _Box | None:
    return _Box(n) if n else None


def boxed(n: int) -> Box | None:
    return Box(n) if n else None


print(get(0), boxed(1), f"{get(0)!r}", str(get(0)), repr(get(0)))
print(f"{get(2)}".startswith("<__main__._Box object at 0x"))
