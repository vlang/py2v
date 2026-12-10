# Companion of list_count_value.py: the text is a parameter passed two values, so the
# count() call is translated rather than evaluated during translation.
def show(text: str) -> None:
    print(text.count("bc"))


show("abcabc")
show("bcb")
