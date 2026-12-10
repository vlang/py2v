"""An index past the end of a tuple and `min` of an empty one raise a catchable error in
Python and stop V, so they keep master's emission."""
from itertools import combinations

try:
    for t in combinations([4, 7], 2):
        print(t[2])
except IndexError:
    print("caught")
try:
    for t in combinations([1, 2], 0):
        print(min(t))
except ValueError:
    print("caught")


def stepped(n: int) -> None:
    try:
        for t in combinations(range(0, 3, n), 2):
            print(t[0], t[1])
    except ValueError:
        print("caught")


stepped(0)
