def collect(value: int, items: list[int] = [0]):
    view = items
    view.append(value)
    items.append(value + 1)
    print(items)


collect(1)
collect(7, [9])
collect(3)
