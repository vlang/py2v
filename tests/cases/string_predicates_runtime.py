# Companion of string_predicates.py: each receiver is one of two ASCII literals chosen at
# run time, so the predicates are translated, as plain V calls, rather than folded.
def show(flip: bool) -> None:
    digits = "hello123" if flip else "12345"
    word = "HELLO" if flip else "hello"
    mixed = "hello" if flip else "hello123"
    blank = "x" if flip else "   "
    title = "hello world" if flip else "Hello World"

    print(digits.isdigit())
    print(word.isalpha())
    print(mixed.isalnum())
    print(blank.isspace())

    print(word.islower())
    print(word.isupper())
    print(title.istitle())

    print(digits.isalpha())


show(False)
show(True)
