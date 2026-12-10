"""Module values computed by builtins that print nothing become constants."""

PLANCK = 6.6261 * pow(10, -34)
NAMES = ["delta", "alpha", "charlie"]
COUNT = len(NAMES) + 1
ORDERED = sorted(NAMES)
LONGEST = max(len("delta"), len("charlie"))
SHORTEST = min([5, 3, 8])
MAGNITUDE = abs(-7) + round(2.6)
LABEL = str(COUNT) + "x"
WHOLE = int(7.9)
RATIO = float(COUNT) / 8
LETTERS = chr(65) + chr(0x263A)
CODE = ord("a")
HEX_DIGITS = "0123456789" + "abcdef"
ROOT = RATIO ** 2
TAGS = [str(COUNT), str(RATIO), "z"]
SHIFTED = 1 << 10
CUBES = {"two": pow(2, 3), "ten": pow(10, 3)}


def energy(frequency: float) -> float:
    return PLANCK * frequency


def sizes() -> list[int]:
    return [COUNT, LONGEST, SHORTEST, MAGNITUDE, WHOLE, CODE, SHIFTED]


def describe() -> str:
    return LABEL + " " + LETTERS + " " + ", ".join(ORDERED) + " " + str(RATIO)


def is_hex(text: str) -> bool:
    return all(char in HEX_DIGITS for char in text)


def has_cube(name: str) -> bool:
    return name in CUBES


def labels() -> str:
    return str(TAGS) + " " + str(ROOT)


print(round(energy(1e34), 4))
print(sizes())
print(describe())
print(is_hex("c0ffee"), is_hex("tea"))
print(has_cube("two"), has_cube("six"), len(CUBES))
print(labels())
