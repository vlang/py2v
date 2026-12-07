def squares(n: int) -> list[int]:
    return [i * i for i in range(n)]


nums: list[int] = [3, 1, 2]
empty: list[int] = []
flags: list[bool] = [True, False]
ratios: list[float] = [0.5, 2.0, 1e16]
words: list[str] = ["it's", "ok"]
print(*nums, sep=",")
print(*squares(4), sep=", ")
print(*nums)
print("Sorted order is:", *nums)
print(*empty, "after empty")
print("a", *empty, "b", sep="|")
print(*flags, *ratios)
print(*words, sep="-", end="!\n")
print(*nums, end="")
print()
