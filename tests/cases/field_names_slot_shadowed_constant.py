class A:
    LIMIT = 3

    def f(self) -> int:
        return self.LIMIT


class B(A):
    __slots__ = ("LIMIT",)


try:
    print(B().f())
except AttributeError:
    print("caught")
