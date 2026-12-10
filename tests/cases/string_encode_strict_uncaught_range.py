def encode(text: str) -> bytes:
    return text.encode("latin-1")


print(encode("a€€b🙂"))
