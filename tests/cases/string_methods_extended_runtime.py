# Companion of string_methods_extended.py: each receiver is one of two ASCII literals
# chosen at run time, so the calls are translated, as plain V calls, rather than folded.
def show(first: bool) -> None:
    s = "hello world" if first else "big apple"
    print(s.capitalize())
    print(s.title())

    fruit = "banana" if first else "cherry"
    digits = "123" if first else "12a"
    letters = "abc" if first else "ab1"
    mixed = "abc123" if first else "abc-123"
    print(fruit.count("a"))
    print(digits.isdigit())
    print(letters.isalpha())
    print(mixed.isalnum())


show(True)
show(False)
