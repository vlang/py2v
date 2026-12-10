# Bytes that a value declared `bytes | None` holds show as Python shows them: as None, as the
# bytes, and where V reads the value itself under its None test.


def encoded(text: str) -> bytes | None:
    return text.encode() if text else None


def show(data: bytes | None) -> None:
    if data is not None:
        print(data, f"<{data}>", str(data))
    else:
        print("no data")
    print(data, f"[{data}]", "%s" % data, "{}".format(data))
    print(str(data), repr(data))


show(b"it's\n")
show(b"")
show(None)
print(encoded("ab"), encoded(""), f"{encoded('ab')!r}")
print(str(encoded("ab")), str(encoded("")), repr(encoded("ab")))
print((encoded("ab"), 1), (encoded(""), 2))
