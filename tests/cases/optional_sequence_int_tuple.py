# A tuple of ints that a value declared `T | None` holds shows as Python shows it where V reads
# the value itself, under its None test.


def show(pair: tuple[int, int] | None, run: tuple[int, ...] | None) -> None:
    if pair is not None:
        print(pair, f"<{pair}>", str(pair))
    if run is not None:
        print(run, f"<{run}>", str(run))
    else:
        print("no run")


show((1, -2), (3, 4, 5))
show((0, 0), (7,))
show(None, None)
