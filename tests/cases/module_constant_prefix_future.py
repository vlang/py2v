"""A future statement only selects how the file is compiled, so a computed module value below
one is still a constant that functions read."""
from __future__ import annotations

Z = 2
A = Z + 3
NAMES = [Z, A]


def f() -> int:
    return A


def g() -> int:
    return NAMES[0] * 10 + NAMES[1] + len(NAMES)


print(f(), g())
