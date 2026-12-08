def harmonic_mean(values: list) -> float:
    answer = 0
    for val in values:
        answer += 1 / val
    return len(values) / answer


def product(values: list):
    answer = 1
    for value in values:
        answer *= value
    return answer


def spread(values: list):
    low = 0
    high = 0
    for value in values:
        if value < low:
            low = value
        if high < value:
            high = value
    return high - low


print(harmonic_mean([1, 2, 4]))
print(harmonic_mean([0.5, 2]))
print(product([2, 3, 4]))
print(product([1.5, 2]))
print(spread([3, -2, 7]))
print(spread([0.5, -1.5]))
