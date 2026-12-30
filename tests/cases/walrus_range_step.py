def stepped_walrus(n: int) -> list[int]:
    up = [y for x in range(1, n, 2) if (y := x * 10) > 10]
    down = [y for x in range(n, 0, -2) if (y := x + 1) > 2]
    return up + down


def main() -> None:
    print(stepped_walrus(8))


main()
