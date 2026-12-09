from collections import Counter, defaultdict


def lookup(table: dict[str, int], key: str) -> int:
    return table[key]


missing = defaultdict(int)
tally = Counter(["a", "b", "a"])
print(missing["zz"], tally["zz"], tally["a"])
print(lookup(missing, "yy"), lookup(tally, "xx"))
plain = {"a": 1}
try:
    print(plain["zz"])
except KeyError as e:
    print("plain", e)
