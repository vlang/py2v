class A:
    def __init__(self):
        self.COUNT = 3

    def get(self) -> int:
        return self.COUNT


class B(A):
    def __init__(self):
        super().__init__()
        self.COUNT = 8


print(B().get())
