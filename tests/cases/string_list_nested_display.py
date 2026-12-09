def probe(s: str):
    print([s.splitlines(True)])
    print((s.splitlines(True),))
    print((s.split("\r"), s.split()))
    print(str([s.split("\n")]))
    print("{}".format(([s.split("b")],)))


probe("a\r\nb\u2028")
