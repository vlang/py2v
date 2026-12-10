from __future__ import annotations


def number(n: int) -> int | None:
    print("number", n)
    return None if n < 0 else n


def ratio(n: int) -> float | None:
    return None if n < 0 else n / 2


def flag(n: int) -> bool | None:
    return None if n < 0 else n > 0


def word(n: int) -> str | None:
    return None if n < 0 else "ab" * n


def items(n: int) -> list[int] | None:
    return None if n < 0 else list(range(n))


def table(n: int) -> dict[str, int] | None:
    if n < 0:
        return None
    out: dict[str, int] = {}
    for i in range(n):
        out[str(i)] = i
    return out


class Counter:
    def __init__(self, start: int | None) -> None:
        self.value = start

    def get(self) -> int | None:
        return self.value

    def take(self) -> int | None:
        value = self.value
        if value is not None:
            self.value = value - 1 if value > 0 else None
        return value


def describe(n: int) -> str:
    parts = []
    if number(n):
        parts.append("int")
    if not ratio(n):
        parts.append("no-float")
    parts.append("bool" if flag(n) else "no-bool")
    if word(n) and items(n):
        parts.append("str+list")
    if table(n) or flag(n):
        parts.append("dict|bool")
    return " ".join(parts)


def main() -> None:
    for n in (-1, 0, 2):
        print(f"{n} {describe(n)}")
    print(f"{[n for n in range(-1, 3) if items(n)]} {[n for n in range(-1, 3) if not table(n)]}")
    counter = Counter(2)
    steps = 0
    while counter.take():
        steps += 1
    left = counter.get()
    print(f"{steps} {'none' if left is None else 'some'} {'set' if Counter(0).get() else 'unset'}")
    assert Counter(3).get()
    if Counter(5).get():
        if number(1):
            print("nested")


main()
