class Store:
    def load(self) -> dict[str, int]:
        return {"a": 1, "b": 2}

    def pick(self, key: str) -> int:
        return self.load().get(key, 0)

    def total(self) -> int:
        n = 0
        for k, v in self.load().items():
            n += v
        return n


if __name__ == "__main__":
    s = Store()
    print(s.pick("a"), s.pick("z"), s.total())
