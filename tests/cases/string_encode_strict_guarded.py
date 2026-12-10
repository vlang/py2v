def encode(text: str) -> bytes:
    try:
        return text.encode("ascii")
    except UnicodeEncodeError:
        return b"?"


print(encode("ok"), encode("AZ09"))
