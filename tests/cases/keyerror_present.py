class Tally:
    def __init__(self) -> None:
        self.hits = 0

    def plus(self, n: int) -> int:
        return self.hits + n


def fill(row: dict[str, int]) -> None:
    row["seen"] = 1


words = ["to", "be", "or", "not", "to", "be"]
counts: dict[str, int] = {}
for word in words:
    if word not in counts:
        counts[word] = 0
    counts[word] += 1
total = 0
for word in words:
    total += counts[word] * counts[word]
print(counts, total, [counts[w] for w in words], f"{counts['to']:>3}|{counts['be']}")
codes = {97: "a", 98: "b"}
print("".join(codes[ord(c)] for c in "abba"), codes[ord("a")].upper())
rows: dict[str, dict[str, int]] = {"x": {"n": 3}, "y": {"n": 4}}
for name in ["x", "y"]:
    fill(rows[name])
    row = rows[name]
    row["n"] += rows[name]["n"]
print(rows, rows["x"]["n"] < rows["y"]["n"])
paths: dict[int, list[int]] = {0: [], 1: [0]}
for step in range(4):
    paths[step % 2].append(step)
first = paths[0]
first.append(100)
print(paths[0], len(paths[1]), paths[1][-1], sum(paths[0]), paths[1].pop(), paths[1])
tallies: dict[str, Tally] = {"t": Tally()}
acc = 0
for _ in range(3):
    acc = tallies["t"].plus(acc) + 1
print(acc, tallies["t"].hits)
flags: dict[bool, str] = {True: "yes", False: "no"}
print(flags[total > 0], flags[total < 0])


def put(table: dict[str, int], value: int) -> int:
    table["b"] = value
    return value


order: dict[str, int] = {"a": 1, "b": 2}
try:
    print(put(order, order["a"] + 10) + order["b"])
    print(put(order, order.get("a", 0) + 20) + order["b"])
except KeyError:
    print("unreachable")


DIGITS: dict[str, int] = {"black": 0, "blue": 6}


def read_digits(colors: list[str]) -> str:
    number = ""
    for color in colors:
        if color not in DIGITS:
            raise ValueError(color)
        number = number + str(DIGITS[color])
    return number


print(read_digits(["black", "blue"]))
