def locate(text: str, needle: str, start: int, stop: int):
    print(text.find(needle, start, stop))
    print(text.rfind(needle, start, stop))
    print(text.count(needle, start, stop))
    print(text.startswith(("É", "a"), start, stop))
    print(text.endswith(("🙂", "x"), start, stop))


locate("Éaa🙂x", "a", 1, -1)
locate("Éaa🙂x", "", -99, 99)
locate("Éaa🙂x", "", 10, 99)
locate("Éaa🙂x", "🙂", -2, 4)


def exact_index(text: str, needle: str, offset: int):
    try:
        print(text.index(needle, offset))
        print(text.rindex(needle, offset))
    except ValueError:
        print("missing")


exact_index("éáa", "a", 0)
exact_index("éáa", "b", 0)
