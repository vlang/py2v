"""A module-level underscore read after the loop retains master's emission."""

from itertools import combinations_with_replacement

for _ in combinations_with_replacement("ab", 2):
    print("one result")
    break

print(len(_))
