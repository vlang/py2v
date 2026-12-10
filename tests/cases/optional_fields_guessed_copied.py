class Engine:
    def __init__(self, power: int) -> None:
        self.power = power


class Car:
    def __init__(self) -> None:
        self.engine = None

    def fit(self, power: int) -> None:
        self.engine = Engine(power)


car = Car()
print(car.engine is None)
car.fit(5)
engine = car.engine
engine.power = 9
print(car.engine.power, engine is car.engine)
