# Companion of string_search_negative_end.py: the text is a parameter passed two values,
# so the searches are translated rather than evaluated during translation.
def show(text: str) -> None:
    print(text.rfind("", -1, -9), text.count("é", -9, -2))


show("éàü")
show("ééx")
