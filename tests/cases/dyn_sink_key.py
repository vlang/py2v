# A runtime value used as the key of a dict written with text keys is converted to text.

COLORS = {"Black": 0, "Brown": 1, "Red": 2}


def digits(bands: list) -> str:
    out = ""
    for color in bands:
        if color not in COLORS:
            raise ValueError(str(color) + " is not a color")
        out = out + str(COLORS[color])
    return out


def tally(keys: list) -> int:
    counts = {"a": 0, "b": 0}
    for k in keys:
        if isinstance(k, str):
            counts[k] += 1
    return counts["a"] * 10 + counts["b"]


print(digits(["Brown", "Red", "Black"]))
try:
    print(digits(["Red", 5]))
except ValueError as e:
    print(e)
print(tally(["a", "b", "a", 3]))
print(COLORS["Red"])
