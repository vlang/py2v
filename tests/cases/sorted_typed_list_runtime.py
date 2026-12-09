# Companion of sorted_typed_list.py: the text is a parameter passed two values, so the
# sorted() call is translated rather than evaluated during translation.
def show(text: str) -> None:
    print(sorted(text))


show("hello")
show("bca")
