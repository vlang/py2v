class C:
    def __init__(self):
        self.x = None
        self.y = None

    def put(self):
        self.x = 2.5
        self.y = True

    def number(self) -> float:
        return self.x

    def flag(self) -> bool:
        return self.y


c = C()
c.put()
print(c.number(), c.flag())
