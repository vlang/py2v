d: dict[str, int] = {"a": 1}
try:
    d.reverse(1)
except AttributeError:
    print("AttributeError")
