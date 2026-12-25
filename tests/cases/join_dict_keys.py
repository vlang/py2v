RATES: dict[str, float] = {"km/h": 1.0, "mph": 1.609344, "m/s": 3.6}


def choices() -> str:
    return f"Units: {', '.join(RATES)}"


def labels(items: dict[str, int]) -> str:
    return "|".join(items)


print(choices())
print(labels({"third": 3, "first": 1, "second": 2}))
empty: dict[str, int] = {}
print(labels(empty))
print(labels({"solo": 1}))
cities = {"Tokyo": 1, "Berlin": 2}
cities["Tokyo"] = 3
print("→".join(cities))
print(".".join(["a", "b"]))
words = ["east", "west"]
print("/".join(words, **{}))
options: dict[str, str] = {}
print("|".join(words, **options))
print(len(options))
