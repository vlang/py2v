# Companion of string_methods.py: the word is one of two ASCII literals chosen at run time,
# so upper() and lower() are translated, as plain V calls, rather than folded.
def show(shout: bool) -> None:
    word = "hello" if shout else "WORLD"
    print(word.upper())
    print(word.lower())


show(True)
show(False)
