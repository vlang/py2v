def identity(value):
    return value


def lines(value: str):
    slots = [value.splitlines(True)]
    print(slots[0])
    print(identity(value.splitlines()))
    print("lines={}".format(value.splitlines(True)))


lines("a\r\nb\u2028c\n")
lines("é\u2003")
