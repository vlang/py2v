class B:
    def __repr__(self) -> str:
        return "base"


class D(B):
    pass


class E(B):
    def __repr__(self) -> str:
        return "e"


print(D())
print(E())
print(B())
