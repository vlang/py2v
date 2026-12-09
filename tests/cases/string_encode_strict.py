def encode(text: str) -> None:
    print(text.encode("ascii"), text.encode("latin-1"))
    print(text.encode(encoding="ascii", errors="strict"), text.encode("latin_1", "strict"))


encode("plain text")
encode("")
encode("~\x7f")


def latin(text: str) -> None:
    print(text.encode("latin-1"), text.encode("latin1"))


latin("café ÿ")
latin("\x80\xa0")
