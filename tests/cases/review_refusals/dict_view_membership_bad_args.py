d: dict[str, int] = {"a": 1}
try:
    print(1 in d.values(9))
except TypeError:
    print("TypeError")
