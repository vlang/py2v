# The program's own zip is not the builtin: the comprehension is not rewritten.
def zip(a, b):
    return [(b[0], a[0])]


xs = [1, 2]
ys = [3, 4]
print([p ** q for p, q in zip(xs, ys)])
