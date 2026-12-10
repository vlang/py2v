# Companion of bytes_text.py: the text is a parameter passed two values, so the
# encode() call is translated rather than evaluated during translation.
def show(text: str) -> None:
    print(text.encode(), b"")


show("é")
show("ab")
