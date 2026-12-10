from math import inf, nan


def binary_pair(a: int, b: int) -> str:
    width = max(a.bit_length(), b.bit_length())
    return f"0b{(a & b):0{width}b}"


def integral(value: float) -> bool:
    return value.is_integer()


width = 6
print(binary_pair(5, 32), (0).bit_length(), (-37).bit_length())
print(integral(2.0), integral(2.25), integral(inf), integral(nan))
print(f"{3.14159:.{2}f}")
print(f"{'ab':>{width}}|")
