def probe(s: str, sep: str):
    try:
        print(s.split(sep))
    except ValueError:
        print("caught")


def last(s: str, sep: str) -> list[str]:
    return s.rsplit(sep, 1)


probe("abc", "")
probe("a,b", ",")
try:
    print(last("a,b,c", ""))
except ValueError as error:
    print("outer", error)
print(last("a,b,c", ","))
try:
    print("abc".split(""))
except ValueError as error:
    print("constant", error)
