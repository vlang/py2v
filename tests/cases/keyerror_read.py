def peek(x: dict[str, int]) -> int:
    return x["zz"]


def guarded(x: dict[str, int], key: str) -> int:
    try:
        return x[key]
    except KeyError:
        return -1


def twice(x: int) -> int:
    return x * 2


CODES = {"a": 1}


def code(key: str) -> int:
    try:
        found = CODES[key]
    except KeyError:
        found = -1
    return found


def constant() -> int:
    return CODES["q"]


class Box:
    def __init__(self) -> None:
        self.m: dict[int, str] = {1: "one"}

    def show(self, n: int) -> None:
        try:
            print(self.m[n])
        except KeyError as e:
            print("field", e)


d: dict[str, int] = {"a": 1}
try:
    print(d["zz"])
except KeyError as e:
    print("KeyError", e)
lists = {"a": [1]}
try:
    print(lists["q"])
except KeyError:
    print("list value")
box = Box()
try:
    print(box.m[5])
except KeyError as e:
    print("int key", e)
box.show(1)
box.show(2)
try:
    print(peek(d))
except KeyError as e:
    print("from function", e)
try:
    print(twice(d["it's"]) + 1)
except LookupError as e:
    print("argument", e)
nested: dict[str, dict[str, int]] = {"a": {"b": 2}}
try:
    print(nested["a"]["c"])
except KeyError as e:
    print("inner", e)
try:
    print(nested["x"]["b"])
except Exception as e:
    print("outer", e)
try:
    nested["a"]["q"]
    print("unreachable")
except KeyError:
    print("bare read")
try:
    print(f"value={d['n']}")
except (ValueError, KeyError) as e:
    print("f-string", e)
words = ["a", "b"]
try:
    print(d[words.pop()])
except KeyError as e:
    print("call key", e, words)
negative = {-1: "end"}
print(negative[-1])
try:
    print(negative[-2])
except KeyError as e:
    print("negative", e)
print(guarded(d, "a"), guarded(d, "b"), twice(d["a"]), nested["a"]["b"])
print(code("a"), code("b"))
try:
    constant()
except KeyError as e:
    print("constant", e)
