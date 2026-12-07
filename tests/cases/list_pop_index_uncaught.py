def take_three(values: list[int]) -> int:
    first = values.pop(0)
    second = values.pop(0)
    third = values.pop(0)
    return first + second + third


take_three([1, 2])
