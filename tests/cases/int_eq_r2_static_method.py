class Helper:
    @staticmethod
    def items() -> list[int]:
        return [3, 1, 2]

if __name__ == "__main__":
    xs = Helper.items()
    print(sorted(xs), sum(xs), xs == [3, 1, 2])
