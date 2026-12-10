# A width, a fill or a flag formats the value an Optional holds, as on master; `%s` and a bare `%d`
# or `{}` show it as Python's text.


class Box:
    def __init__(self, val: int) -> None:
        self.val = val


def f(n: int) -> int | None:
    return n if n > 0 else None


def box(n: int) -> Box | None:
    return Box(n) if n else None


print("%05d" % f(3), "<%5d>" % f(3), "<%-4d>" % f(7))
print("{:05}".format(f(3)), "<{:5}>".format(f(4)), "{0:3}|{1}".format(f(3), f(0)))
print("%d and %s" % (f(3), f(0)), "<%5s|%-5s>" % (f(3), f(0)))
x = f(3)
b = box(4)
if x is not None:
    print("{:05}".format(x), "%05d" % x, "%s" % x)
if b is not None:
    print("{0.val}".format(b))
