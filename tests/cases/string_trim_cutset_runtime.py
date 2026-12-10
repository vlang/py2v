# Companion of string_trim_cutset.py: each text is a parameter passed several values, so
# the trims are translated rather than evaluated during translation.
def digits(text: str) -> None:
    print(text.strip("01289"))
    print(text.lstrip("012"))
    print(text.rstrip("012"))


def accents(text: str) -> None:
    print(text.strip("é"))
    print(text.strip("🙂́"))
    print(text.strip(""))


def spaces(text: str) -> None:
    print(text.strip(None))
    print(text.lstrip())
    print(text.rstrip(None))


digits("0123456789")
digits("102x012")
accents("éêxêé")
accents("🙂é🙂")
accents(" abc ")
spaces("\x1c\u2003text\xa0")
spaces("\v\u2003text ")
spaces(" text\v\u2003")
