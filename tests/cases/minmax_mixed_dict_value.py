def table(a: int, b: float) -> None:
    d = {"hi": max(a, b), "lo": min(a, b)}
    print(d["hi"], d["lo"], d)


a: int = 4
b: float = 3.5
d = {"k": max(a, b)}
print(d["k"])
table(4, 3.5)
table(4, 4.5)
