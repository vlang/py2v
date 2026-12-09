def py2v_unsupported_str_identity() -> str:
    return "a user function"


def rebuilt(value: str) -> bool:
    return value is "".join(list(value))


s = "0123"
print(rebuilt(s))
# CPython folds no f-string into a literal concatenation, so this is a new object.
print((f"{'a'}" + "b") is "ab")
