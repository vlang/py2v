"""Module comprehensions and comparisons that stay locals of main: each calls code of this
file, could raise where V would not, reads a value that changes, iterates a set, holds
containers, bools or text with a quote, chooses its elements, compares a tuple with a
list, chooses between an int and a float, makes ints of floats, changes, or runs after a
print."""


def is_prime(n: int) -> bool:
    return n > 1 and all(n % d for d in range(2, n))


STEP = 0
NUMBERS = [3, 1, 2]
DIGITS = {1, 2, 3}
PRIMES = [n for n in range(10) if is_prime(n)]
INVERSES = [1 / n for n in range(1, 4)]
STEPPED = [n for n in range(0, 10, STEP + 2)]
GROWING = [n for n in NUMBERS]
FROM_SET = [d * 2 for d in DIGITS]
GRID = [[0] * 2 for _ in range(2)]
PAIRS = [a + b for a in range(2) for b in range(2)]
TRACKED = [n * 2 for n in range(3)]
CHECKS = [n > 1 for n in range(3)]
LABELS = ["big" if n > 1 else "small" for n in range(3)]
FALLBACKS = [n or 9 for n in range(3)]
MARKS = {"'": 1, "a": 2}
NAMES = [mark for mark in MARKS]
SAME = (STEP, 1) == [STEP, 1]
CHOSEN = STEP if STEP else 1.5
WHOLES = [int(n / 2) for n in range(3)]
print("start")
LATE = [n + 1 for n in range(3)]


def show() -> None:
    print(PRIMES, INVERSES, STEPPED, GROWING, FROM_SET, GRID, PAIRS, TRACKED, LATE)
    print(CHECKS, LABELS, FALLBACKS, NAMES, SAME, CHOSEN, WHOLES)


NUMBERS.append(4)
TRACKED.append(7)
show()
