"""Retain Python's catchable indexing, extrema, range and size errors."""

from itertools import permutations


def stepped(step: int) -> None:
    try:
        for t in permutations(range(0, 3, step), 2):
            print(len(t))
    except ValueError:
        print("range")


try:
    for out_of_bounds in permutations("abc", 2):
        print(out_of_bounds[2])
except IndexError:
    print("index")

try:
    for minimum in permutations("abc", 0):
        print(min(minimum))
except ValueError:
    print("min")

try:
    for maximum in permutations("abc", 0):
        print(max(maximum))
except ValueError:
    print("max")

try:
    for negative_size in permutations("abc", -1):
        print(len(negative_size))
except ValueError:
    print("negative")

try:
    for wrong_type in permutations("abc", 2.5):
        print(len(wrong_type))
except TypeError:
    print("type")

try:
    for out_of_range_size in permutations("abc", 9223372036854775808):
        print(len(out_of_range_size))
except OverflowError:
    print("overflow")

try:
    for allocation_size in permutations("abc", 9223372036854775807):
        print(len(allocation_size))
except MemoryError:
    print("allocation")

def negative(size: int) -> None:
    try:
        for t in permutations("abc", size):
            print(len(t))
    except ValueError:
        print("dynamic negative")


stepped(0)
negative(-1)
