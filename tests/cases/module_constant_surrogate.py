"""Python can hold an unpaired surrogate (`chr(0xd800)`) that V turns into another character,
so a constant built from one stays a local of main."""
A = str(chr(0xD800))


def f():
    return A


print(f())
