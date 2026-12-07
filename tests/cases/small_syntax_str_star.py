def nums() -> list[int]:
    return [4, 5]


xs = [1, 2]
print(str([*xs, 3]))
print(str([*nums(), len(nums())]), str([0, *xs]))
ys = ["a"]
print(1, [*ys, "b"])
print("n", [*xs, len(xs)], sep="|")
