class Cache:
    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self.data: dict[str, int] = {}
        self.order: list[str] = []

    def put(self, key: str, value: int) -> None:
        if key in self.data:
            self.order.remove(key)
        elif len(self.order) >= self.capacity:
            oldest = self.order.pop(0)
            del self.data[oldest]
        self.data[key] = value
        self.order.append(key)

    def forget(self, key: str) -> None:
        del self.data[key]


cache = Cache(2)
cache.put("a", 1)
cache.put("b", 2)
cache.put("c", 3)
print(cache.data, cache.order)
cache.forget("b")
print(cache.data, "b" in cache.data, len(cache.data))
