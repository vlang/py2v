# Python's case predicates ignore uncased characters: digits, spaces, punctuation and `_`.
# Each receiver is one of two ASCII literals chosen at run time, so the predicates are
# translated rather than folded.
class Probe:
    def islower(self) -> str:
        return "own islower"

    def isupper(self, loud: bool) -> bool:
        return loud

    def istitle(self) -> str:
        return "own istitle"


def show(flip: bool) -> None:
    spaced = "hello 123" if flip else "HELLO 123"
    titled = "Hello 123" if flip else "Hello_World"
    quoted = "They'Re" if flip else "123Abc"
    shouted = "HELLO" if flip else "Hello world"
    mixed = "aB" if flip else "Ab-Cd!"
    short = "A" if flip else ""
    digits = "123" if flip else "z"
    print(spaced, spaced.islower(), spaced.isupper(), spaced.istitle())
    print(titled, titled.islower(), titled.isupper(), titled.istitle())
    print(quoted, quoted.islower(), quoted.isupper(), quoted.istitle())
    print(shouted, shouted.islower(), shouted.isupper(), shouted.istitle())
    print(mixed, mixed.islower(), mixed.isupper(), mixed.istitle())
    print(short, short.islower(), short.isupper(), short.istitle())
    print(digits, digits.islower(), digits.isupper(), digits.istitle())


if __name__ == "__main__":
    show(True)
    show(False)
    probe = Probe()
    print(probe.islower(), probe.isupper(True), probe.istitle())
