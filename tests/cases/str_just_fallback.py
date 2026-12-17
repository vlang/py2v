# The star import stops the frontend from tagging these calls as string edits, so
# ljust/rjust/center reach the direct method fallback of the transpiler.
from math import *


class Tally:
    def __init__(self) -> None:
        self.count = 0

    def text(self, value: str) -> str:
        self.count += 1
        return value

    def width(self, value: int) -> int:
        self.count += 1
        return value


class Label:
    def __init__(self, name: str) -> None:
        self.name = name

    def ljust(self, width: int) -> str:
        return "<" + self.name + str(width)

    def rjust(self, width: int, fill: str) -> str:
        return fill + self.name + ">" + str(width)

    def center(self, width: int) -> str:
        return "|" + self.name + "|" + str(width)


def pad(text: str) -> None:
    print("[" + text.ljust(6) + "]")
    print("[" + text.rjust(6, "·") + "]")
    print("[" + text.center(7, "·") + "]")
    print("[" + text.center(2) + "]")


tally = Tally()
print("[" + tally.text("ab").ljust(tally.width(5), tally.text("*")) + "]")
print("[" + tally.text("ab").rjust(tally.width(5), tally.text("-")) + "]")
print("[" + tally.text("ab").center(tally.width(6), tally.text("=")) + "]")
print(tally.count)
pad("café")
pad("hi")
label = Label("x")
print(label.ljust(3))
print(label.rjust(4, "#"))
print(label.center(5))
print(floor(2.5))
