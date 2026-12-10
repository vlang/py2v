class C:
    def __init__(self):
        self.x = [None]

    def put(self):
        self.x[0] = "abc"


c = C()
c.put()
print([c.x[0]])
print((c.x[0],))
print([c.x[0], 1], (1, c.x[0]))
