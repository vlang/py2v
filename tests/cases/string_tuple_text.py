print(tuple("0123"))
print(str(tuple("")))
print(repr(tuple("'")))
print(repr(tuple("é🙂")))


def show(value: str):
    print(tuple(value))
    print(repr(tuple(value)))


show("é")
show("é🙂")
