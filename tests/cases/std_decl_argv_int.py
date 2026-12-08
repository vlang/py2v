import sys


def main() -> None:
    if len(sys.argv) > 1:
        try:
            n = int(sys.argv[1])
        except ValueError:
            print("not a number")
            return
        print(n * 2, int(sys.argv[-1]) + 1)
    else:
        print("no argument")


if __name__ == "__main__":
    main()
