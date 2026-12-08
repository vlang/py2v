class Table:
    def __init__(self) -> None:
        self.m: dict[int, int] = {1: 2}


table = Table()
table.m[5] += 1
print(table.m[1])
