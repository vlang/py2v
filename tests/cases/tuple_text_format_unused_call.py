a = ("a", "b")


def side():
    print("side")


def other() -> int:
    print("other")
    return 1


print("{0}-{0}".format(a, side()))
print("{0}|{0}".format(a, x=side()))
print("{1}-{0}".format(a, other()))
