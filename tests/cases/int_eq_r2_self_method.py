class Base:
    def items(self) -> list[int]:
        return [3, 1, 2]

    def run(self) -> None:
        xs = self.items()
        print(sorted(xs), sum(xs), xs == [3, 1, 2])

class Child(Base):
    pass

if __name__ == "__main__":
    Child().run()
