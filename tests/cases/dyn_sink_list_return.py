# An empty list returned under a declared `list[T]` takes T from the annotation.


def submasks(mask: int) -> list[int]:
    assert isinstance(mask, int) and mask > 0, f"mask must be positive, got {mask}"
    all_submasks = []
    submask = mask
    while submask:
        all_submasks.append(submask)
        submask = (submask - 1) & mask
    return all_submasks


def harmonic(n_term: str) -> list[str]:
    n = int(n_term)
    series = []
    for temp in range(n):
        series.append(f"1/{temp + 1}" if series else "1")
    return series


def rows(n: int) -> list[list[int]]:
    grid = []
    for i in range(n):
        grid.append([i] * i)
    return grid


def main() -> None:
    print(submasks(13))
    print(harmonic("4"))
    print(rows(3))


main()
