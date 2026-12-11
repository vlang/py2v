class Gauge:
    def __init__(self) -> None:
        self.reading = None
        self.count = 0

    def read_int(self) -> None:
        self.reading = 3
        self.count += 1

    def read_float(self) -> None:
        self.reading = 2.5
        self.count += 1

    def reset(self) -> None:
        self.reading = None


gauge = Gauge()
print(gauge.reading, gauge.reading is None)
gauge.read_int()
print(gauge.reading, gauge.reading == 3, gauge.count)
gauge.read_float()
print(gauge.reading, gauge.reading is None, gauge.count)
gauge.reset()
print(gauge.reading, gauge.reading is None)
