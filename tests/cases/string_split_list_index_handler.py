def find_key(text: str, sep: str, key: str) -> int:
    return text.split(sep).index(key)


for sep, key in [(",", "b"), (",", "z"), ("", "a")]:
    try:
        print(find_key("a,b", sep, key))
    except ValueError:
        print("ValueError for key", key)
