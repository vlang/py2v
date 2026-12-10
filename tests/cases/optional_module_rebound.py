from __future__ import annotations


def get(n: int) -> int | None:
    return None if n < 0 else n


def name(n: int) -> str | None:
    return None if n < 0 else "ab"[:n]


for k in (-1, 0, 2):
    v = get(k)
    while v:
        v = v - 1
    print(v)
    s = name(k)
    if s is not None:
        s = s + "!"
    print(f"{s} {v}")

w = get(3)
if w is not None:
    w = w * 2
print(w, str(w))
total = get(-1)
for k in (1, 2):
    if total is None:
        total = k
    else:
        total = total + k
print(f"total {total}")
