# The element calls a function that grows the list enumerate() follows, which a
# fixed range(len(xs)) would not: not rewritten.
xs = [1, 2, 3]


def grow(value):
    xs.append(value)
    return value


print([grow(x) ** i for i, x in enumerate(xs) if i < 5])
print(xs)
