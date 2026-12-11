# A pool whose items come from iterating a set keeps master's list-identity stop: V and CPython
# iterate a set in different orders, so the selections would come out in another order.
from itertools import combinations_with_replacement as f

xs = set([3, 1, 2])
for t in f(list(xs), 2):
    print(t[0], t[1])
doubled = {x * 2 for x in [3, 1, 2]}
for a, b in f(list(doubled), 2):
    print(a, b)
