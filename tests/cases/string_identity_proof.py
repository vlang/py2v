label = "a"
alias = label
print(label is alias)


class Holder:
    def __init__(self):
        self.value: str = "text"


holder = Holder()
print(holder.value is holder.value)
