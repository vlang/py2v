# A tuple or set of bools, which V holds as an array, shows as Python shows it: in parentheses
# with True and False, a one-item tuple with its comma, and a set in hash order, False first.
# A NamedTuple's tuple field, which V holds as runtime values, shows the same way.
from typing import NamedTuple


class Row(NamedTuple):
    flags: tuple[bool, bool]
    one: tuple[bool]
    rest: tuple[bool, ...]


def show(flags: set[bool]) -> str:
    return f"flags {flags}"


xs = [3, 1, 2]
pair = (xs[0] > xs[1], xs[1] > xs[2])
one = (xs[0] > 2,)
many: tuple[bool, ...] = (True, True, False)
print(pair, one, many)
print(str(pair), f"{one}", f"{many!r}", f"{pair!a}", "pair:", pair)
print("%s and %r" % (pair, one), "{} {}".format(pair, (xs[2] > 5,)))
print(tuple([x > 1 for x in xs]), tuple(x == 1 for x in xs))
print((xs[0] > 1, xs[0] > 5), str((xs[1] < 0,)))
print(*pair, pair == (True, False), len(many))
seen = {x > 1 for x in xs}
print(seen, str(seen), f"{seen}")
print({xs[0] > 9, xs[1] > 9}, str({xs[0] > 0}))
print(set([x > 5 for x in xs]), show({True, False, True}))
row = Row((True, False), (xs[0] > 5,), ())
print(row.flags, str(row.one), f"<{row.rest}>", "%s" % (row.flags,), "{}".format(row.one))
