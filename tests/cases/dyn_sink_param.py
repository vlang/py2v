# A runtime value passed to a declared `int` or `str` parameter is converted there.


def is_even(number: int) -> bool:
    return number % 2 == 0


def shout(word: str) -> str:
    return word.upper() + "!"


def describe(flag: bool) -> str:
    return "yes" if flag else "no"


def best(weights: list[int], capacity: int, index: int) -> int:
    if index >= len(weights) or capacity <= 0:
        return 0
    return max(best(weights, capacity, index + 1), weights[index])


def first_even(values: list) -> str:
    # `values` is a bare list: its items are runtime values.
    if is_even(values[0]):
        return "even"
    return "odd"


def greet(names: list) -> str:
    return shout(names[1])


def flag_text(flags: list) -> str:
    return describe(flags[0]) + " " + describe(flags[1])


def remaining(weights: list, capacity: int, index: int) -> int:
    # `capacity - weights[index]` is a runtime value too.
    return best([1, 5, 3], capacity - weights[index], index)


print(first_even([4, "x"]), first_even([7, "y"]))
print(greet(["a", "bob"]), greet([1, "x"]))
print(flag_text([True, False]))
print(remaining([2, 4], 10, 0), remaining([3, "x"], 9, 0))
print(is_even(10), shout("native"), describe(1 > 2))
