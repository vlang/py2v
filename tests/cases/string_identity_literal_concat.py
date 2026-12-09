def joined() -> bool:
    return ("a" + "b") is "ab"


print(("a" + "b") is "ab")
print(("ab" + "c") is not "abc")
print(joined())
assert ("x" + "y") is "xy"
print(("a" + "b") is "ab" and ("é" + "a") is "éa")
