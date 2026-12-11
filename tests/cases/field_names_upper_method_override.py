class A:
    def PrintValue(self) -> int:
        return self.Value()

    def Value(self) -> int:
        return 1


class B(A):
    def Value(self) -> int:
        return 3


print(B().PrintValue())
