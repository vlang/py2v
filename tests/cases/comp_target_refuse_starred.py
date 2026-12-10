# zip(*rows) has no fixed number of operands: not rewritten.
rows = [[1, 2, 3], [4, 5, 6]]
print([a ** b for a, b in zip(*rows)])
