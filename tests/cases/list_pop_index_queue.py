def drain(start: int) -> int:
    queue = [start]
    seen = 0
    while queue:
        node = queue.pop(0)
        seen += 1
        if node < 3:
            queue.append(node + 1)
    return seen


def bfs(graph: dict[int, list[int]], start: int) -> list[int]:
    order = []
    visited = [False] * len(graph)
    visited[start] = True
    queue = [start]
    while queue:
        node = queue.pop(0)
        order.append(node)
        for neighbor in graph[node]:
            if not visited[neighbor]:
                visited[neighbor] = True
                queue.append(neighbor)
    return order


def josephus(n: int, k: int) -> int:
    circle = list(range(1, n + 1))
    current = 0
    while len(circle) > 1:
        current = (current + k - 1) % len(circle)
        circle.pop(current)
    return circle[0]


print(drain(0))
print(bfs({0: [1, 2], 1: [3], 2: [3], 3: []}, 0))
print(josephus(7, 3))
