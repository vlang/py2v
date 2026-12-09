def shown(xs: list[int], ys: list[int]) -> None:
    print({a * b for a in xs for b in ys})
    print(str({a * b for a in xs for b in ys}))
    print(list({a * b for a in xs for b in ys}))
    print(f"{ {a * b for a in xs for b in ys} }")
    print([{a * b for a in xs for b in ys}])
    for item in {a * b for a in xs for b in ys}:
        print(item)


if __name__ == "__main__":
    shown([3, 2, 1], [1, 2])
