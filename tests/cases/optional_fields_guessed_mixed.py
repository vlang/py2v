class First:
    def __init__(self) -> None:
        self.name = "first"
        self.next = None


class Second:
    def __init__(self) -> None:
        self.name = "second"
        self.next = None


class Holder:
    def __init__(self) -> None:
        self.item = None

    def use_first(self) -> None:
        self.item = First()

    def use_second(self) -> None:
        self.item = Second()


class Counter:
    def __init__(self) -> None:
        self.next = None

    def bump(self) -> None:
        self.next = 1


holder = Holder()
holder.use_first()
print(holder.item.name)
holder.use_second()
print(holder.item.name)
first = First()
first.next = First()
counter = Counter()
counter.bump()
print(first.next.name, counter.next)
