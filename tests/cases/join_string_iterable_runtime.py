# Companion of join_string_iterable.py: the joined values are parameters passed several
# values, so the join() calls are translated rather than evaluated during translation.
def bars(text: str) -> None:
    print("|".join(text))


def glue(text: str) -> None:
    print("".join(text))


def pair(first: str, second: str) -> None:
    print("|".join([first, second]))


bars("aβ")
bars("a\u0301😀")
bars("")
bars("z")
glue("aβ")
glue("z")
pair("a", "β")
pair("", "x")
