# Bytes that a value declared `bytes | None` holds show as Python shows them where V reads the
# value itself, under its None test.


def show(data: bytes | None) -> None:
    if data is not None:
        print(data, f"<{data}>", str(data))
    else:
        print("no data")


show(b"it's\n")
show(b"")
show(None)
