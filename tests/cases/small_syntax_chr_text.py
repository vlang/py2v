def decode(encoded: list[int]) -> str:
    return "".join(chr(elem + 96) for elem in encoded)


def spaced(codes: list[int]) -> str:
    return "-".join([chr(code) for code in codes])


def upper(word: str) -> str:
    return "".join(chr(ord(char) - 32) if "a" <= char <= "z" else char for char in word)


def swap_case_at(word: str, i: int) -> str:
    return word[:i] + chr(ord(word[i]) - 32) + word[i + 1 :]


def pair(a: int, b: int) -> str:
    return chr(a) + chr(b)


print(decode([13, 25, 14, 1, 13, 5]))
print(spaced([72, 105, 33]))
print(upper("hello World 42"))
print(swap_case_at("python", 0), swap_case_at("python", 3))
print(pair(80, 121))
