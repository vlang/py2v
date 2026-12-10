class A:
    def __init__(self):
        self.value = self.val

    @property
    def val(self) -> int:
        return 1


class B(A):
    @property
    def val(self) -> int:
        return 2


print(B().value)
