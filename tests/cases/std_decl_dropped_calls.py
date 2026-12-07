import sys


def double(n: int) -> int:
    """
    >>> double(2)
    4
    """
    return n * 2


sys.set_int_max_str_digits(0)

if __name__ == "__main__":
    __import__("doctest").testmod()
    print(double(21))
