def encode(text: str) -> bytes:
    return text.encode("ascii")


print(encode("naïve"))
