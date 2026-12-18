from typing import TypeAlias

Word: TypeAlias = int
MASK: Word = 0xFFFF_FFFF_FFFF_FFFF


def show(n: int) -> None:
    print(n, hex(n), oct(n))


def show_word(value: Word) -> None:
    print(hex(value))


def custom_oct(n: int) -> str:
    def oct(value: int) -> str:
        return "octal " + str(value)

    return oct(n)


def main() -> None:
    for n in [0, 1, 7, 8, 15, 16, 255, -1, -8, -42, -255]:
        show(n)
    print(hex(True), oct(True), hex(False), oct(False))
    big = -(1 << 62)
    print(hex(big), oct(big))
    print(hex(-big), oct(-big))
    print(hex(-9223372036854775807 - 1), oct(-9223372036854775807 - 1))
    show_word(MASK)
    text = hex(48879)
    print(text.upper(), len(oct(64)))
    raw = b"AZ"
    print(hex(raw[0]), oct(raw[1]))
    print(custom_oct(9))


if __name__ == "__main__":
    main()
