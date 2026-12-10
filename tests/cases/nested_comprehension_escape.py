print([{x * y for y in range(3)} for x in range(3)])
print([list(g) for g in [(x + y for y in range(2)) for x in range(3)]])
