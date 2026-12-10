"""A builtin that Python stops on for some values keeps master's emission when V would give a
value instead: `int` or `round` of a float (inf, nan), `float` of text, `ord` of a string
longer than one character."""
fs = [float("inf"), 1.0]
ks = [1, 2]
print([int(f) + k for f, k in zip(fs, ks)])
words = ["ab", "c"]
print([ord(w) + k for w, k in zip(words, ks)])
print([float(w) + k for w, k in zip(words, ks)])
print([round(f) + k for f, k in zip(fs, ks)])
ones = [1]
twos = [2]
print([float(a, b) for a, b in zip(ones, twos)])
print([abs(a, b) for a, b in zip(ones, twos)])
print("/".join(str(a, b) for a, b in zip(ones, twos)))
lowest = [-9223372036854775808]
print([abs(x) for i, x in enumerate(lowest)])
infinite = [float("inf")]
print([x for i, x in enumerate(infinite)], tuple(x for i, x in enumerate(infinite)))
