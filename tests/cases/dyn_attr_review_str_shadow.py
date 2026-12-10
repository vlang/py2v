def str(x):
    return "SHADOW"


class C:
    def __init__(self):
        self.x = None

    def put(self):
        self.x = 7


c = C()
c.put()
print(str(c.x))
