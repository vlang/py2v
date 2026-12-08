class CircularQueue:
    def __init__(self, n: int) -> None:
        self.array = [None] * n
        self.front = 0

    def put(self, data: int) -> None:
        self.array[self.front] = data

    def first(self):
        return self.array[self.front]


q = CircularQueue(3)
print(q.first())
q.put(5)
print(q.first())
print(q.array)
