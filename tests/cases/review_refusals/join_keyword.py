units = {"mile": 1}
try:
    print(", ".join(iterable=units))
except TypeError:
    print("keyword")
