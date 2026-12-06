from typing import Any

class Typed:
    def fetch(self) -> int | None:
        return None

class Dyn:
    def fetch(self) -> Any:
        return 1

if __name__ == "__main__":
    t = Typed()
    print(t.fetch() is None, t.fetch() == None)
    got = t.fetch()
    print(got is None, got == None)
