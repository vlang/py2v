"""Names that only a module value read in a function reads stay locals of main when the
value could not be a V constant: rebound, shadowed, declared global, computed after a
print, changed in place, aliased, holding a container, printed unlike CPython by V (a set,
bools or text with a quote in a list, a tuple of floats), dividing by a value that could
be zero, raising an int to a power that could be negative, or repeating text a number of
times that could be negative."""

red = 0
white = 1
colors = (red, white)
red = 5

low = 1
high = 9
bounds = (low, high)

level = 2
levels = [level, level + 1]

first = 1
firsts = [first, 2]
seconds = [first, 3]
alias = seconds

row = 0
grid = [[row], [1]]

switch = True
flags = [switch, False]
quote = "it's"
quoted = [quote, "b"]
rate = 0.5
rates = (rate, 1.5)
one = 1
odds = {one, 3}
scale = 4
share = 1 / scale
inverse_rate = rate ** -1
doubled = 2 ** one
dashes = "-" * one

print("start")
late = 3
lates = [late, 4]


class Range:
    low = 3


def shifted(high: int) -> int:
    return high + 1


def bump() -> None:
    global level
    level = 7


def show() -> None:
    print(colors[0], bounds[0], levels[-1], firsts, seconds, grid, lates)
    print(flags, quoted, rates, odds, share, inverse_rate, doubled, dashes)


bump()
firsts.append(5)
print(shifted(2), Range.low, red, level, alias)
show()
