class Tester:
    def testmod(self) -> None:
        print("RUN")


def __import__(name: str) -> Tester:
    return Tester()


__import__("doctest").testmod()
