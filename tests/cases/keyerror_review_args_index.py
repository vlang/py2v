d: dict[str, int] = {"a": 1}
try:
    print(d["b"])
except KeyError as e:
    print(e.args[0])
