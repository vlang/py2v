# A list or dict that holds bools shows them as Python does, True and False, at every nesting
# level, wherever it becomes text: print, str(), f-strings with and without !r, % and format.


def evens(n: int) -> list[bool]:
    return [i % 2 == 0 for i in range(n)]


def show(flags: list[bool]) -> str:
    return "flags " + str(flags)


def describe(grid: list[list[bool]]) -> str:
    return "\n".join(str(row) for row in grid)


xs = [1, 2, 3]
print([x > 1 for x in xs])
print("compare:", [x == 2 for x in xs], len(xs))
flags = [x < 3 for x in xs]
text = str(flags)
print(text, len(text), text == "[True, True, False]")
print(f"{flags}", f"{flags!r}", f"{flags!a}", f"<{[x > 2 for x in xs]}>")
print("%s|%r" % (flags, flags), "<%s>" % flags, "[%22s]" % (flags,))
print("{} and {}".format(flags, [True]), "{0}".format(evens(2)), "{f}".format(f=flags))
print(show([False, True]), show([]))
print(str(evens(3)) + "!")
grid = [[True, False], [False, True]]
print(str(grid), f"{grid}")
print(describe(grid))
print([str(row) for row in grid])
for row in grid:
    print(f"row {row}", str(row))
seen = {}
seen[3] = True
seen[1] = False
print(str(seen), f"{seen}")
votes = {True: 2, False: 1}
print(votes, str(votes))
table = {0: [True], 1: [False, True]}
print(table, f"{table!r}")
print({n: n > 1 for n in range(4)})
empty: list[bool] = []
print(str(empty), f"{empty}")
empty.append(xs[0] > 0)
print(str(empty))
try:
    raise ValueError(f"bad {flags}")
except ValueError as error:
    print(error)
print([xs[0] > 1, xs[1] > 1], "first:", [[xs[2] == 2]], [xs[0] in xs, xs[1] > 5])
print(str([xs[0] > 1, xs[1] > 1]), f"{[[xs[2] == 2], [xs[0] < 0]]}")
words = ["a", "b"]
print([words[0] == "a", words[1] == "a"], str([w == "b" for w in words]))
print(", ".join(str(flag) for flag in flags))
print(str([1, 0]), f"{['True', 'false']}", str({1: 0}))
