codec = "ascii"
handler = "strict"


def name() -> str:
    return "ascii"


def show(text: str) -> None:
    print(text.encode("us-ascii"), text.encode("cp1252"), text.encode("ISO-8859-1"))
    print(text.encode(*("ascii",)), text.encode(**{"encoding": "ascii"}), text.encode("ascii", errors="STRICT"))
    print(text.encode(codec), text.encode("ascii", handler), text.encode(name()), text.encode(*()))


show("AZ09")
show("x y~")
print("AZ09".encode("us-ascii"), "AZ09".encode(*("ascii",)))
