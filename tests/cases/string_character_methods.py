def examine(value: str):
    print(value.capitalize())
    print(value.upper())
    print(value.isalpha(), value.isalnum(), value.isdigit())
    print(value.islower(), value.isupper(), value.isspace())
    print(value.encode("ascii", "ignore"))
    print(value.encode(encoding="latin-1", errors="replace"))
    print("-".join(value))


examine("ßİ")
examine("²٣")
examine("\x1c\u2003")
examine("é🙂")
