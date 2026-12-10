class Animal:
    def __init__(self, name: str, legs: int = 4) -> None:
        self.name = name
        self.legs = legs * 1
        self.sound = name + "!"

    def speak(self) -> str:
        return self.name + " says " + self.sound


class Dog(Animal):
    def speak(self) -> str:
        return self.name + " barks"


class Puppy(Dog):
    def age(self) -> int:
        return self.legs - 3


class Cat(Animal):
    pass


class Bird(Animal):
    def __init__(self, name: str) -> None:
        super().__init__(name, 2)


class Hooked:
    def __init__(self, n: int) -> None:
        self.n = self.double(n)

    def double(self, n: int) -> int:
        return n * 2


class Kept(Hooked):
    pass


d = Dog("rex")
p = Puppy("bit", legs=5)
c = Cat("tom", 3)
b = Bird("tweety")
print(d.speak(), d.legs, d.sound)
print(p.speak(), p.age(), c.speak(), c.legs, b.legs)
print(Hooked(5).n, Kept(4).n)
