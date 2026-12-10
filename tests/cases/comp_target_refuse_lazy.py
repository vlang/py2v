# A generator read after the list changes sees the change: not rewritten.
xs = [1, 2, 3]
squares = (x ** i for i, x in enumerate(xs))
xs.append(4)
print(list(squares))
