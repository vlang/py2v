def position(text: str, sep: str, key: str) -> int:
    parts = text.split(",")
    where = text.index(sep)
    return parts.index(key) + where


for key in ["b", "z"]:
    try:
        print(position("a,b", ",", key))
    except ValueError:
        print("missing", key)
try:
    print(position("ab", ";", "a"))
except ValueError as error:
    print("no separator:", error)
