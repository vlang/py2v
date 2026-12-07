# Results of round() and of a tuple of shared lists used inside larger
# expressions keep their Python type and value.

def rows(n: int) -> tuple[list[int], list[int]]:
    first = [0] * n
    second = [1] * n
    first[0] = 7
    return first, second


def part(x: float) -> float:
    return round(x)


x = 2.675
a = 2.5
b = 0.125
n = 1234
print(str(round(x, 2)), round(a), round(b, 1))
print(sum([round(x), 1]), max(round(x), 2), min(round(a, 0), 1.5))
print(round(round(x, 2), 1), round(x, 2) * 2, 2 * round(x, 2), round(x, 2) + round(b, 2))
print(round(n, -2) * 2, round(n, -2) + round(n, 1), str(round(n, -1)) + "!")
print(round(x, 2) * 2 + 1, -round(x, 2), abs(round(-x, 2)), round(x, 2) / 2)
print([round(v, 1) for v in [0.25, 0.35]], [round(v) * 2 for v in [0.5, 1.5]])
print(f"{round(x, 2) * 2} {round(a) * 3}", part(2.5) * 2, part(3.5) + 0.5)
t = rows(2)
print("t=" + str(t), len(str(t)), str(t) * 2, f"{t}{t}")
print(str(rows(1)) + str(rows(1)), [str(rows(1))])
