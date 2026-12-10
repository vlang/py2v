"""A future statement below other statements does not compile in CPython, so it does not count
as silent for a computed value below it."""
Z = 2
from __future__ import annotations
A = Z + 3


def f():
    return A


print(f())
