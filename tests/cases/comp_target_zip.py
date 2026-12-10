# A comprehension over zip() of two or three lists of different lengths is said
# over an index up to the shortest length.
def trapped(heights: tuple[int, ...]) -> int:
    length = len(heights)
    if length == 0:
        return 0
    left = [0] * length
    right = [0] * length
    left[0] = heights[0]
    for k in range(1, length):
        left[k] = max(heights[k], left[k - 1])
    right[-1] = heights[-1]
    for k in range(length - 2, -1, -1):
        right[k] = max(heights[k], right[k + 1])
    return sum(min(a, b) - h for a, b, h in zip(left, right, heights))


print(trapped((0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1)))
print(trapped(()))

xs = [3, 1, 4, 1]
ys = [1, 5]
zs = [9, 2, 6]
print([a ** b for a, b in zip(xs, ys)])
print([a ** b for a, b in zip(ys, xs)])
print(sum(a * b ** c for a, b, c in zip(xs, ys, zs)))
print([c - a ** b for a, b, c in zip(zs, xs, ys) if c > 1])
print(min(a ** b for a, b in zip(xs, zs)), max(a ** b for a, b in zip(zs, xs)))
print(any(a ** b > 50 for a, b in zip(xs, zs)), all(a ** b > 1 for a, b in zip(xs, zs)))
print("".join(str(a ** b) for a, b in zip(xs, ys)))
