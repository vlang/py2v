"""Preserve the list-identity stops that hide defects in unrelated lowering."""

from itertools import permutations


def set_iteration(number: int) -> int:
    answer = set()
    for digits in permutations(list(str(number))):
        answer.add("".join(digits))
    return max(int(value) for value in answer)


def mutate(items: list[int]) -> int:
    items.append(1)
    return len(items)


def pass_copy() -> int:
    left = [1]
    right = [2]
    for order in permutations(left + right):
        return mutate(list(order))
    return 0


print(set_iteration(123))
print(pass_copy())
