d: dict[bool, int] = {True: 1}
try:
    print(d[False])
except KeyError as e:
    print(str(e), e.args)

s: dict[str, int] = {"a": 1}
try:
    print(s["it's"])
except LookupError as e:
    print(e.args)

n: dict[int, int] = {1: 2}
try:
    print(n[-5])
except Exception as e:
    print(str(e), e.args)
