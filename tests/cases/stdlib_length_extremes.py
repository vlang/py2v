def shortest(words: list[str]) -> str:
    return min(words, key=len)


def longest(words: list[str]) -> str:
    return max(words, key=len) if words else ""


items = ["éé", "abc", "xyz", "中中"]
print(shortest(items), longest(items))
print(longest([]), max(["🐍", "xx"], key=len), min(["🐍", "xx"], key=len))
