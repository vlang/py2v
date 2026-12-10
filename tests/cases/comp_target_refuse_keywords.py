# zip() and enumerate() with keywords are not rewritten.
xs = [1, 2]
ys = [3, 4]
print([p ** q for p, q in zip(xs, ys, strict=True)])
print([x ** i for i, x in enumerate(xs, start=1)])
