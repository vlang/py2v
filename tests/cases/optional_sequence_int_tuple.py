# A tuple of ints that a value declared `T | None` holds shows as Python shows it: as None, as
# the tuple, and where V reads the value itself under its None test.


def span(n: int) -> tuple[int, int] | None:
    return (n, n + 1) if n else None


def show(pair: tuple[int, int] | None, run: tuple[int, ...] | None) -> None:
    if pair is not None:
        print(pair, f"<{pair}>", str(pair))
    if run is not None:
        print(run, f"<{run}>", str(run))
    else:
        print("no run")
    print(pair, run, f"[{pair}] [{run}]", "%s" % (run,), "{}".format(pair))
    print(str(pair), repr(run))


show((1, -2), (3, 4, 5))
show((0, 0), (7,))
show(None, None)
print(span(1), span(0), f"{span(2)!r}", "%s" % (span(3),), "{}".format(span(4)))
print(str(span(1)), str(span(0)), repr(span(2)))
print((span(1), 2), (span(0), 3))
