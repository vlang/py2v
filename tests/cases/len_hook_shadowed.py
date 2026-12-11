class Bag:
    def __init__(self) -> None:
        self.n = 2

    def __len__(self) -> int:
        return self.n


def len(b: Bag) -> int:
    return 7


print(len(Bag()))
