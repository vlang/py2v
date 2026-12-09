def grow(values: list[int]) -> None:
    values.append(9)


def bump(table: dict[str, int], key: str) -> None:
    table[key] += 1


counts: dict[str, int] = {"a": 1}
try:
    counts["zz"] += 1
except KeyError as e:
    print("add", e)
try:
    counts["yy"] *= 3
except KeyError as e:
    print("multiply", e)
try:
    bump(counts, "xx")
except KeyError as e:
    print("in function", e)
graph: dict[int, list[int]] = {1: [2]}
try:
    graph[7].append(1)
except KeyError as e:
    print("append", e)
try:
    graph[8][0] = 1
except KeyError as e:
    print("item store", e)
grid: dict[str, dict[str, int]] = {"a": {"b": 1}}
try:
    grid["a"]["zz"] += 1
except KeyError as e:
    print("nested add", e)
try:
    grid["q"]["b"] = 1
except KeyError as e:
    print("nested store", e)
try:
    del counts["nope"]
except KeyError as e:
    print("del", e)
print(len(counts), len(graph), len(grid), len(grid["a"]))
counts["a"] += 4
counts["a"] *= 3
bump(counts, "a")
graph[1].append(3)
graph[1][0] += 10
grow(graph[1])
grid["a"]["b"] += 5
grid["a"]["c"] = 2
del grid["a"]["c"]
print(counts, graph[1], grid)
