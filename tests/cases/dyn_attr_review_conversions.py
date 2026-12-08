class C:
    def __init__(self):
        self.x = None

    def put(self):
        self.x = "café 'q'"


c = C()
c.put()
print(f"{c.x!r}")
print(f"{c.x!a}")
print(f"{c.x!s}|{c.x}")
