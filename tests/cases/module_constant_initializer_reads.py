"""Module names that only another constant's value reads become constants too."""

red = 0
white = 1
blue = 2
colors = (red, white, blue)

ORIGIN = 10
STEP = 3
OFFSET = ORIGIN + STEP
LIMITS = [OFFSET, OFFSET * 2]

GREETING = "hello"
WORDS = [GREETING, "world"]
LOUD = {GREETING: 1, "bye": 2}

NUMERAL = "12"
PARSED = int(NUMERAL)

unused = 5
count = 0
count = count + 1


def sort_colors(sequence: list[int]) -> list[int]:
    return [c for c in colors for item in sequence if item == c]


def within(value: int) -> bool:
    return LIMITS[0] <= value <= LIMITS[1]


def greet() -> str:
    return " ".join(WORDS) + " " + str(GREETING in LOUD)


def next_number() -> int:
    return PARSED + 1


print(sort_colors([2, 0, 1, 2, 0]))
print(within(15), within(30))
print(greet(), next_number())
print(unused, count, ORIGIN)
