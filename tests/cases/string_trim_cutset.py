print("0123456789".strip("01289"))
print("102x012".lstrip("012"))
print("102x012".rstrip("012"))
print("éêxêé".strip("é"))
print("🙂é🙂".strip("🙂́"))
print(" abc ".strip(""))
print("\x1c\u2003text\xa0".strip(None))
print("\v\u2003text ".lstrip())
print(" text\v\u2003".rstrip(None))


def trim(value: str, cutset: str) -> str:
    return value.strip(cutset)


print(trim("🙂abc🙂", "🙂"))
