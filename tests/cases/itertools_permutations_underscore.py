"""A module-level underscore read after the loop retains master's emission."""

from itertools import permutations

for _ in permutations("ab"):
    print("one result")
    break

print(len(_))
