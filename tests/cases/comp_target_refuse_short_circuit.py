"""`any` and `all` stop at their first decisive item, and V's `.map(...)` computes every item
first, so a generator whose item can raise keeps master's emission there."""
xs = [4, 0]
ys = [2, 0]
print(any(a // b > 1 for a, b in zip(xs, ys)))
print(all(a // b > 1 for a, b in zip(ys, xs)))
