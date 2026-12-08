class C:
    def __init__(self):
        self.x = None

    def put(self):
        self.x = -7


c = C()
c.put()
print(c.x // 3, c.x // -2, 7 // c.x)
