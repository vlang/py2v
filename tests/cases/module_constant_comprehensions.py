"""Module comprehensions over constants become constants that functions read."""

MORSE = {"A": ".-", "B": "-...", "C": "-.-."}
REVERSE = {code: letter for letter, code in MORSE.items()}
LETTERS = [letter for letter in MORSE.keys()]
LENGTHS = {letter: len(code) for letter, code in MORSE.items() if letter != "B"}
SQUARES = [n * n for n in range(5)]
EVENS = [n for n in range(10) if n % 2 == 0 and n > 2]
COUNTDOWN = [n for n in range(5, 0, -1)]
POWERS = {str(digit): digit**5 for digit in range(10)}
ALPHABET = "abcde"
VOWELS = [char for char in ALPHABET if char in "aeiou"]
SIGNS = [str(-n) for n in range(-2, 2)]
LIMIT = len(SQUARES) + len(EVENS)
# `int` of a float may raise in Python (inf, nan), so constants go above this main local
TRIANGLES = [int(0.5 * n * (n + 1)) for n in range(1, 8)]


def decode(code: str) -> str:
    return REVERSE[code]


def digit_power_sum(number: int) -> int:
    return sum(POWERS[digit] for digit in str(number))


def describe() -> str:
    return " ".join(LETTERS) + " " + " ".join(VOWELS) + " " + " ".join(SIGNS)


def square(index: int) -> int:
    return SQUARES[index] + LIMIT


print(decode(".-"), decode("-.-."), len(LENGTHS))
print(digit_power_sum(4150), TRIANGLES, COUNTDOWN)
print(describe(), EVENS)
print(square(3))
print(LENGTHS, SQUARES)
