def edit(text: str, count: int):
    print(text.replace("", "🙂", count))
    print(text.replace("a", "x", count))
    print(text.split(None, count))
    print(text.rsplit(None, count))
    print(text.split(",", count))
    print(text.rsplit(",", count))
    print(text.splitlines(keepends=True))
    print(text.expandtabs(count))
    print(text.ljust(12, "🙂"))
    print(text.rjust(12, "🙂"))


edit(" a,a\u2003b\r\nc\t🙂 ", 0)
edit(" aé,a\u2003b\r\nc\t🙂 ", 2)
edit(" a,a\u2003b\r\nc\t🙂 ", -1)
