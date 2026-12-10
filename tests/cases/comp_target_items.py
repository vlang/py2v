# d.items() in a comprehension keeps the map's own pair iteration.
def show(d: dict[str, int]) -> None:
    print([k + "=" + str(v ** 2) for k, v in d.items()])
    print(sum(v ** len(k) for k, v in d.items()))
    print(min(v ** 2 - len(k) for k, v in d.items()))
    print(max(v ** 2 for k, v in d.items()))
    print(any(v ** 2 > 10 for k, v in d.items()), all(v ** 2 > 10 for k, v in d.items()))
    print("".join(f"{k}{v ** 2}" for k, v in d.items()))


prices = {"apple": 3, "kiwi": 5}
show(prices)
print([k * v for k, v in prices.items() if v ** 2 > 9])
print(sum(v ** 2 for k, v in prices.items()), max(v ** 2 for k, v in prices.items()))
print(any(v ** 2 > 9 for k, v in prices.items()), all(v ** 2 > 9 for k, v in prices.items()))
print("".join(k * v for k, v in prices.items()))
