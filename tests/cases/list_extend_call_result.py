def reversed_copy(items: list[str]) -> list[str]:
    return items[::-1]


words = ["a"]
more = ["b", "c"]
words += more[::-1]
print(words)
words.extend(more + words)
print(words)
words += reversed_copy(more)
print(words)

numbers = [1]
numbers += [2, 3][::-1]
numbers.extend(numbers + [4])
print(numbers)

ratios = [0.5]
ratios += ratios + [1.5]
ratios.extend(ratios[::-1])
print(ratios)

kept = ["s"]
alias = kept
kept += more[::-1]
kept.extend(more[::-1])
print(kept, alias)
