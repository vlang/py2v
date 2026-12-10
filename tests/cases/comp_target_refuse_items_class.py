# A class of the program may define items(): only a dict's items are its pairs.
class Bag:
    def items(self):
        return [("a", 1), ("b", 2)]


bag = Bag()
print([k * v for k, v in bag.items()])
