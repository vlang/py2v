def readers(xs: list[int], ys: list[int]) -> None:
    print(sorted({a * b for a in xs for b in ys}))
    print(len({a * b for a in xs for b in ys}))
    print(sum({a * b for a in xs for b in ys}))
    print(min({a * b for a in xs for b in ys}))
    print(max({a * b for a in xs for b in ys}))
    print(any({a - b for a in xs for b in ys}))
    print(all({a - b for a in xs for b in ys}))
    print(4 in {a * b for a in xs for b in ys})
    print(5 not in {a * b for a in xs for b in ys})


def words(heads: list[str], tails: list[str]) -> int:
    seen = {h + t for h in heads for t in tails}
    if "ay" in seen:
        print("zz" not in seen)
    print(min(seen), max(seen))
    print(sorted({h + t for h in heads for t in tails}))
    return len(seen)


def scaled(xs: list[float], ks: list[float]) -> None:
    print(sorted({x * k for x in xs for k in ks}))
    print(len({x * k for x in xs for k in ks}))


def positions(xs: list[int]) -> str:
    return f"{len({i for i, v in enumerate(xs) if v > 1})} of {len(xs)}"


def main() -> None:
    readers([3, 2, 1], [1, 2])
    print(words(["b", "a"], ["y", "x"]))
    scaled([1.5, 0.5], [1.0, 3.0])
    print(positions([1, 2, 3, 2]))


if __name__ == "__main__":
    main()
