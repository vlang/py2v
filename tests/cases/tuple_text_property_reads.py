class C:
    @property
    def value(self):
        return "hello"

    @property
    def size(self):
        return 2.5


c = C()
print(c.value)
print((c.value, "a"))
print(str(c.value), (c.size, 1.5))
print(c.size)
