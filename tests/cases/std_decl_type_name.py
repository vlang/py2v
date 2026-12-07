def reverse_bits(number: int) -> str:
    if not isinstance(number, int):
        return f"cannot reverse an object of type {type(number).__name__}"
    bits = ""
    for _ in range(8):
        bits += str(number % 2)
        number >>= 1
    return bits


def check_id(input_str: str) -> str:
    if not isinstance(input_str, str):
        return f"Expected str as input, found {type(input_str)}"
    return str(input_str.isdigit())


def describe(count: int, label: str, flag: bool) -> str:
    names = f"{type(count).__name__} {type(label).__name__} {type(flag).__name__}"
    return names + f": {type(label)} {type(count)!r} " + type(flag).__name__


if __name__ == "__main__":
    print(reverse_bits(9), check_id("123"))
    print(describe(3, "a", True))
