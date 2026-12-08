def and_gate(*inputs: int) -> int:
    return int(all(inputs))


def or_gate(*inputs: int) -> int:
    return int(any(inputs))


def nonzero(a: float, b: float, c: float) -> bool:
    return all((a, b, c))


def some_text(items: list[str]) -> bool:
    return any(items)


def all_flags(flags: list[bool]) -> bool:
    return all(flags)


def rows_filled(rows: list[list[int]]) -> bool:
    return all(rows)


nums = [3, 1, 2]
empty: list[int] = []
print(and_gate(1, 1, 0), and_gate(1, 1), or_gate(0, 0), or_gate(0, 2))
print(nonzero(1.0, 0.5, 2.0), nonzero(1.0, 0.0, 2.0))
print(some_text(["", ""]), some_text(["", "x"]))
print(all_flags([True, True]), all_flags([True, False]), all_flags([]))
print(rows_filled([[1], [2, 3]]), rows_filled([[1], []]))
print(all(x > 0 for x in nums), any(x > 2 for x in nums), any(empty), all(empty))
