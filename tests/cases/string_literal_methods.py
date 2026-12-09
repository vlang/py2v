print("ΟΣ".lower())
print("Straße".casefold())
print("İ".lower())
print("é".isalpha())
print("²".isdigit())
print("é".isidentifier())
print("é\ta\n\tb".expandtabs(3))
print("a\r\nb\u2028c\n".splitlines(True))
print("  a b c ".rsplit(None, 1))
print("a".replace("a", "x", 0))
print("éa".find("a"))
print("éa".index("a"))
print("abc".startswith(("x", "ab")))
print("é".encode("ascii", "ignore"))
print("abé".translate({97: "🙂", 98: None}))
print(repr("a:b:c".partition(":")))
print(sorted("é🙂aé"))
print(dict.fromkeys("é🙂aé"))


def format_results(value: str):
    print("contains={}".format("é" in value))
    print("ends={0}".format(value.endswith("🙂")))


format_results("xé🙂")
format_results("x")
