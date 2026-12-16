def pair(label: str, n: int) -> tuple[str, int]:
    print(label)
    return label, n


print([pair("one", 1), pair("two", 2)])
print([pair("it's", 3)])
