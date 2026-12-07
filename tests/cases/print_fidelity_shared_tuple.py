# A tuple whose items are shared lists (lists that keep their identity
# across calls) prints as a Python tuple of lists, at any depth.


def matrix_chain_order(array: list[int]) -> tuple[list[list[int]], list[list[int]]]:
    n = len(array)
    matrix = [[0 for _ in range(n)] for _ in range(n)]
    sol = [[0 for _ in range(n)] for _ in range(n)]
    for chain_length in range(2, n):
        for a in range(1, n - chain_length + 1):
            b = a + chain_length - 1
            matrix[a][b] = 1000000000
            for c in range(a, b):
                cost = matrix[a][c] + matrix[c + 1][b] + array[a - 1] * array[c] * array[b]
                if cost < matrix[a][b]:
                    matrix[a][b] = cost
                    sol[a][b] = c
    return matrix, sol


def rows(n: int) -> tuple[list[int], list[int]]:
    first = [0] * n
    second = [1] * n
    first[0] = 7
    return first, second


print(matrix_chain_order([10, 30, 5]))
result = matrix_chain_order([30, 35, 15, 5])
print(result)
print("tables:", result, len(result))
print(str(matrix_chain_order([1, 2])))
print(f"{matrix_chain_order([4, 5, 6])}!")
print(repr(rows(2)))
pair = rows(3)
print(pair, rows(1))
matrix, sol = result
print(matrix[1], sol)
