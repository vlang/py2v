# Unresolved keyword/starred arguments and wrong arity on list.extend are refused.
class Pair:
    def extend(self, a: int, b: int) -> int:
        return a - b


xs = [1, 2]
xs.extend([3], [4])
xs.extend(iterable=[3])
p = Pair()
print(p.extend(b=2, a=7))
