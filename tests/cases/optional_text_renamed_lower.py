# A class with neither __str__ nor __repr__ has Python's default text, an object identity, even
# when V names it differently (`Py2v_item`); py2v refuses such an object rather than print a V struct.


class item:
    def __init__(self, n: int) -> None:
        self.n = n


def get(n: int) -> item | None:
    return item(n) if n else None


print(get(0), f"{get(0)!r}", str(get(0)), repr(get(0)))
print(f"{get(2)}".startswith("<__main__.item object at 0x"))
