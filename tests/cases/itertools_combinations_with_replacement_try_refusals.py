"""Retain Python's catchable indexing, extrema, range and size errors."""

from itertools import combinations_with_replacement


def stepped(step: int) -> None:
    try:
        for t in combinations_with_replacement(range(0, 3, step), 2):
            print(len(t))
    except ValueError:
        print("range")


try:
    for out_of_bounds in combinations_with_replacement("abc", 2):
        print(out_of_bounds[2])
except IndexError:
    print("index")

try:
    for minimum in combinations_with_replacement("abc", 0):
        print(min(minimum))
except ValueError:
    print("min")

try:
    for maximum in combinations_with_replacement("abc", 0):
        print(max(maximum))
except ValueError:
    print("max")

try:
    for negative_size in combinations_with_replacement("abc", -1):
        print(len(negative_size))
except ValueError:
    print("negative")

try:
    for wrong_type in combinations_with_replacement("abc", None):
        print(len(wrong_type))
except TypeError:
    print("type")

try:
    for out_of_range_size in combinations_with_replacement("abc", 9223372036854775808):
        print(len(out_of_range_size))
except OverflowError:
    print("overflow")

try:
    for allocation_size in combinations_with_replacement("abc", 9223372036854775807):
        print(len(allocation_size))
except MemoryError:
    print("allocation")

def negative(size: int) -> None:
    try:
        for t in combinations_with_replacement("abc", size):
            print(len(t))
    except ValueError:
        print("dynamic negative")


stepped(0)
negative(-1)
