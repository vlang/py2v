def grow(items: list[int]) -> None:
    items.append(len(items))


first = [1, 2]
second = [3]
joined = first[:1] + second + first[1:]
joined[0] = 10
joined.append(20)
print(first, second, joined)
first.append(4)
second[0] = 30
print(first, second, joined)
twice = [n for n in first] + first
twice[0] = -1
print(first, twice)

total = [5]
alias = total
total += total[:1] + [n * 2 for n in total]
print(total, alias)
total = total[1:] + [7]
print(total, alias)

owner = [0]
same = owner
grow(same)
merged = [n for n in owner] + owner
grow(merged)
print(owner, same, merged)

rows = [[1], [2]]
copied = rows[:1] + rows[1:]
copied[0].append(9)
copied.append([3])
print(rows, copied)
