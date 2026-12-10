def elements(highs: list[int], lows: list[int], halves: list[int]) -> None:
    print([v + 1 for v in highs], [v - 1 for v in lows])
    print([-v for v in lows], [abs(v) for v in lows], [abs(v) for v in highs])
    print([v * 2 for v in halves], [v * -2 for v in halves], [-v - 1 for v in highs])


def filters(highs: list[int], lows: list[int], halves: list[int]) -> None:
    print([v for v in highs if v + 1 > 0], [v for v in lows if v - 1 < 0])
    print([v for v in lows if -v > 0], [v for v in lows if abs(v) > 0])
    print([v for v in halves if v * 2 > 0])


def generators(highs: list[int], lows: list[int], halves: list[int]) -> None:
    print(sum(v + 1 for v in highs if v), min(v - 1 for v in lows), max(-v for v in lows))
    print(any(abs(v) == 9223372036854775807 for v in lows), sum(v * 2 for v in halves))
    print(all(v - 1 < 0 for v in lows), max(abs(v) for v in highs))


def loops(highs: list[int], lows: list[int], ones: list[int]) -> None:
    print([a + b for a, b in zip(highs, ones)], [a - b for a, b in zip(lows, ones)])
    print([i + v for i, v in enumerate(highs)], [-v + i for i, v in enumerate(lows)])
    print({i: v + 1 for i, v in enumerate(highs)}, {i: abs(v) for i, v in enumerate(lows)})
    print([v + w for v in highs for w in ones])


def nested(rows: list[list[int]]) -> None:
    print([[v - 1 for v in row] for row in rows], [[abs(v) for v in row] for row in rows])
    print([sum(v // 2 for v in row) for row in rows])


def proven(values: list[int], words: list[str]) -> None:
    print([(v & 255) * 3 for v in values], [(v & 65535) + 1 for v in values])
    print([len(w) + 1 for w in words], [i * 2 for i in range(4)])


def number(text: str) -> int:
    return int(text)


high = number("9223372036854775807")
highs = [high - 1, 0]
lows = [-high, 0]
halves = [high // 2, -(high // 2)]
elements(highs, lows, halves)
filters(highs, lows, halves)
generators(highs, lows, halves)
loops([high - 1], [-high], [1])
nested([[high, -high], [0]])
proven([high, -1, 256], ["", "ab"])
