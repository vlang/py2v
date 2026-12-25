def collect(n: int, items: list[int] = []) -> None:
    items = items + [n]
    print(items)


py2v_default_1 = 10
collect(1)
collect(2)
other = [3]
collect(4, items=other)
print(other)
print(py2v_default_1)
