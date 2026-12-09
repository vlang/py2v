# Companion of center_unicode.py: the text is a parameter passed two values, so the
# center() call is translated rather than evaluated during translation.
def show(text: str) -> None:
    print(text.center(3, "ø"))


show("")
show("é")
