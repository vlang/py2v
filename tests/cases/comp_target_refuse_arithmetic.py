"""V's `/` and a `**` whose result is not an int give inf or nan where Python raises or makes a
complex number, so a comprehension computing either keeps master's emission."""
fs = [1.5, 2.0]
gs = [2.0, 0.5, 3.0]
print(sum(f * g ** 2 for f, g in zip(fs, gs)))
print([f / g ** 2 for f, g in zip(gs, fs)])
zeros = [0.0]
ones = [1.0]
print([a / b for a, b in zip(ones, zeros)])
print([x ** (-1) for i, x in enumerate(zeros)])
negatives = [-1.0]
print([x ** 0.5 for i, x in enumerate(negatives)])
xs = [4, 1]
ys = [2, 0]
print(any(a / b > 1 for a, b in zip(xs, ys)))
minus = [-1]
print([pow(a, b) for a, b in zip(zeros, minus)])
print([a // b for a, b in zip(ones, zeros)], [a % b for a, b in zip(ones, zeros)])
