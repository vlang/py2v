def identity(value: float) -> float:
    return value


print([[identity(len(w) + y) for y in [1, 2]] for w in ["a", "bb"]])
