# Elements that `.map(...)` would not print as Python does are not rewritten:
# a bool, a tuple, and a name `it`.
xs = [3, 1, 4]
print([x ** i > 1 for i, x in enumerate(xs)])
print([(i, x ** 2) for i, x in enumerate(xs)])
it = 2
print([x ** it for i, x in enumerate(xs)])
