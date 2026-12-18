# `!r` of a str in an f-string writes the str's repr: quoted and escaped as CPython does.


def show(w: str) -> str:
    return f"[{w!r}]"


def main() -> None:
    w = "a"
    print(f"{w!r}")
    texts = ["", "it's", 'say "hi"', "both ' and \"", "a\nb\tc\\d", "bell\x07\x7f\r", "caf\u00e9 \xa0\u200b"]
    for s in texts:
        print(f"<{s!r}> {len(s)}")
        print(show(s))
    words = ["x", "y'z", "q\"r"]
    print(" ".join([f"{w!r}" for w in words]))
    n = 3
    print(f"{n!r} {w!r}")


if __name__ == "__main__":
    main()
