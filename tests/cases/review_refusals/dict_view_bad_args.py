class Pair:
    def items(self, a: int, b: int) -> str:
        return str(a) + "-" + str(b)


d = {"a": 1}
try:
    print(d.keys(1))
except TypeError:
    print("TypeError")
print(Pair().items(b=2, a=1))
print(list(d.values(*[])))
