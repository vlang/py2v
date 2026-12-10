"""Module values computed by builtins that stay locals of main: each could raise or give a
complex number or an int beyond V's where V would not, print before the statements above
it, change, be seen changed through an alias, or print unlike CPython in V (a set, a quote
in a list, the text of a list)."""

BASE = 2
NUMBERS = [4, 1, 3]
INVERSE = pow(BASE, -1)
HALF = len(NUMBERS) / BASE
LETTER = chr(BASE + 63)
LARGEST = max(NUMBERS)
MIXED = sum([1.5, 2])
GROWN = sorted(NUMBERS)
SHARED = sorted(NUMBERS)
HANDED = sorted(NUMBERS)
ROOT = (-8) ** (BASE / 3)
VOWELS = set("aeiou")
QUOTES = [chr(39), chr(34)]
LISTED = str(NUMBERS)
BAR = "=" * len(NUMBERS)
HUGE = 1e20
WIDE = int(HUGE)
EDGE = abs(-9223372036854775808)
SMALL = -7
EDGE_NAME = abs(SMALL)
print("start")
LATE = len(NUMBERS) * 2


def grow(values: list[int]) -> None:
    values.append(9)


def show() -> None:
    print(INVERSE, HALF, LETTER, LARGEST, MIXED)
    print(GROWN, SHARED, HANDED, LATE)
    print(ROOT, "e" in VOWELS, QUOTES, LISTED, BAR, WIDE, EDGE, EDGE_NAME)


GROWN.append(5)
alias = SHARED
print(alias)
grow(HANDED)
show()
