"""A module-level `_` counter read after its loop keeps master's emission: the backend names the
loop's counter its own way and leaves the later read unresolved."""
from itertools import count

for _ in count(5):
    print(_)
    break

print(_)
