class Labeler:
    def __init__(self, left: str, right: str) -> None:
        self.left = left
        self.right = right

    def pick_title(self, flag: bool) -> str:
        return (self.left if flag else self.right).title()

    def deep_title(self, n: int) -> str:
        return (
            self.left if n == 0 else self.left if n == 1 else self.left if n == 2 else self.left if n == 3
            else self.left if n == 4 else self.left if n == 5 else self.left if n == 6 else self.left if n == 7
            else self.left if n == 8 else self.left if n == 9 else self.left if n == 10 else self.left if n == 11
            else self.left if n == 12 else self.left if n == 13 else self.left if n == 14 else self.left if n == 15
            else self.left if n == 16 else self.left if n == 17 else self.left if n == 18 else self.left if n == 19
            else self.left if n == 20 else self.left if n == 21 else self.left if n == 22 else self.left if n == 23
            else self.right
        ).title()


def maybe_label(flag: bool) -> str | None:
    return "present" if flag else None


def deep_chain(n: int) -> str:
    return (
        "c0" if n == 0 else "c1" if n == 1 else "c2" if n == 2 else "c3" if n == 3
        else "c4" if n == 4 else "c5" if n == 5 else "c6" if n == 6 else "c7" if n == 7
        else "c8" if n == 8 else "c9" if n == 9 else "c10" if n == 10 else "c11" if n == 11
        else "c12" if n == 12 else "c13" if n == 13 else "c14" if n == 14 else "c15" if n == 15
        else "c16" if n == 16 else "c17" if n == 17 else "c18" if n == 18 else "c19" if n == 19
        else "c20" if n == 20 else "c21" if n == 21 else "c22" if n == 22 else "c23" if n == 23
        else "last"
    ).upper()


def demo(flag: bool, alt: bool) -> None:
    print(("hello world" if flag else "good day").title())
    print(("abc" if flag else "ABC").islower(), ("abc" if flag else "ABC").isupper())
    print(("hi" if flag else "yo").ljust(5, "."))
    print(("x" if flag else ("y" if alt else "z")).upper())
    print(hex(True if flag else False), oct(True if flag else False))
    print((3 if flag else 15).bit_length(), (3 if flag else 15).bit_count())
    print((1 if flag else 3) / 2)
    print(1 if flag else 2.5)
    print(maybe_label(flag))
    lbl = Labeler("alpha beta", "gamma delta")
    print(lbl.pick_title(flag))


def main() -> None:
    demo(True, False)
    demo(False, True)
    demo(False, False)
    print(deep_chain(-1), deep_chain(23))
    print(Labeler("alpha beta", "gamma delta").deep_title(-1))


if __name__ == "__main__":
    main()
