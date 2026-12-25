def put(n: int, xs: list[int] = [0]):
    xs.append(n)
    print(xs)

other: list[int] = [9]
put(1)
put(7, xs=other)
put(3)
print(other)
