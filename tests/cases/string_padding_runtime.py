# Companion of string_padding.py: the text is a parameter passed several values, so the
# padding calls are translated rather than evaluated during translation.
def fill(text: str) -> None:
    print(text.zfill(5))
    print(text.zfill(3))


def pad(text: str) -> None:
    print(text.ljust(6))
    print(text.rjust(6))
    print(text.ljust(6, "*"))
    print(text.rjust(6, "-"))
    print(text.center(6))
    print(text.center(7, "-"))


fill("42")
fill("hello")
pad("hi")
pad("abc")
