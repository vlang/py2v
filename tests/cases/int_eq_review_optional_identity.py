from typing import Any


def misses(d: dict[str, Any], keys: list[str]) -> int:
    n = 0
    for k in keys:
        v: Any | None = None
        if k in d:
            v = d[k]
        if v is None and v == None:
            n += 1
    return n


print(misses({"a": 1, "b": "x"}, ["a", "c", "b", "d"]))
