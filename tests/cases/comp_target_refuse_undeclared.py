# An operand not declared a list may be any iterable: not rewritten.
def powers(xs):
    return [x ** i for i, x in enumerate(xs)]


print(powers([2, 3]))
print(powers((2, 3)))
