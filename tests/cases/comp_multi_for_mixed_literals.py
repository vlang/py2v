def main() -> None:
    print(sorted(set([1, -2.5])))
    print(sorted(set([1, 2.0])))
    print(sorted(set([2.5, 1])))
    print(sorted(set([0, -0.0])))
    print(sorted(set([1, True])))
    print(str(sorted(set([1, 2.5]))))
    print(f"items={sorted(set([2.0, 1]))}")


if __name__ == "__main__":
    main()
