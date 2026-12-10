# A nested target is not rewritten.
pairs = [(1, 2), (3, 4)]
print([i * a ** b for i, (a, b) in enumerate(pairs)])
