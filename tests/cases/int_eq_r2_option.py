from typing import Any

def misses(d: dict[str, Any], keys: list[str], seed: bool) -> int:
    n = 0
    for k in keys:
        v: Any | None = None
        if seed:
            v = 5
        if k in d:
            v = d[k]
        if v == None:
            n += 1
    return n

if __name__ == "__main__":
    print(misses({"a": 1, "b": "x"}, ["a", "c", "b", "d"], False))
