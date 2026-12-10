def total(values: list[int]) -> int:
    return sum(values)


def tail(values: list[int]) -> list[int]:
    return values[1:]


def joined(head: list[int], rest: list[int]) -> list[int]:
    return head[:1] + rest


values = [3, 1, 2]
print(total(tail(values) + values[:1]))
print([n * 10 for n in values[1:] + values[:1]])
for n in tail(values) + [0]:
    print(n)
print(joined(values, [9, 8]))
print(sorted(tail(values) + [0]), max(values[1:] + [7]), min([5] + tail(values)))
print((tail(values) + values)[2], len(values[1:] + values))
print(tail(values) + [0] == [1, 2, 0], values[:1] + values[1:] != values)
print(2 in tail(values) + [5], 5 not in values[1:] + values[:1])
names = ["a", "b"]
print("-".join([name.upper() for name in names] + names[1:]))
table = {"k": tail(values) + [6]}
print(table)
print(str(values[:2] + [4]), f"{tail(values) + [5]}")
first = [1, 2]
second = [3]
print(first == second, (first + second)[1:], (first + second)[::-1])
print(2 in first, (names + names)[1:], (tail(values) + [0])[::-2])
