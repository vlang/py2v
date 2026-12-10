"""itertools.count as the whole iterable of a for statement."""

import itertools
from itertools import count
from itertools import count as counter


def first_square_over(limit: int) -> int:
    for n in count(1):
        if n * n > limit:
            return n
    return -1


def countdown() -> list[int]:
    seen: list[int] = []
    for k in count(10, -3):
        if k < 0:
            break
        seen.append(k)
    return seen


def from_zero() -> int:
    for z in count():
        if z == 3:
            break
    return z


def from_length(items: list[str]) -> int:
    total = 0
    for i in counter(len(items)):
        if i > 5:
            break
        total += i
    return total


def from_parameter(start: int) -> int:
    for n in itertools.count(start, 2):
        if n % 7 == 0:
            return n
    return -1


def nested(limit: int) -> int:
    found = 0
    for i in count(1):
        for j in count(i):
            if j > i + 2:
                break
            found += j
        if i == limit:
            break
    return found


def evens() -> list[int]:
    out = []
    for n in count(0):
        if n > 6:
            break
        if n % 2:
            continue
        out.append(n)
    return out


print(first_square_over(50))
print(countdown())
print(from_zero())
print(from_length(["a", "b"]))
print(from_parameter(3))
print(nested(3))
print(evens())
for _ in count(5):
    print("once")
    break
