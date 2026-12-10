# Objects of classes V names differently show their own __str__ and __repr__ text where a value
# may be None.


class P:
    def __init__(self, n: int) -> None:
        self.n = n

    def __str__(self) -> str:
        return f"P{self.n}"


class _Node:
    def __init__(self, n: int) -> None:
        self.n = n

    def __repr__(self) -> str:
        return f"_Node({self.n})"


class item:
    def __init__(self, n: int) -> None:
        self.n = n

    def __str__(self) -> str:
        return f"item {self.n}"

    def __repr__(self) -> str:
        return f"item({self.n})"


def p(n: int) -> P | None:
    return P(n) if n else None


def node(n: int) -> _Node | None:
    return _Node(n) if n else None


def thing(n: int) -> item | None:
    return item(n) if n else None


print(p(1), p(0), node(2), node(0), thing(3), thing(0))
print(f"{p(1)} {node(2)} {node(2)!r} {thing(3)} {thing(3)!r} {thing(0)!r}")
print("%s %s %r" % (p(4), node(5), thing(6)), "{} {}".format(node(0), thing(7)))
print([node(1), node(0)], [thing(2)], {1: thing(3)}, (node(4), thing(5)))
print(str(p(1)), str(node(2)), repr(node(3)), str(thing(0)), repr(thing(4)))
