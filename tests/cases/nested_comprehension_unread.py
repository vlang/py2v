# Inner comprehensions that read no outer loop name inside their own scope.
xs = [1, 2, 3]
words = ["ab", "cde", "f"]
print([sum(d for d in range(3)) for x in xs])
print([x for x in xs if all(d < 5 for d in range(3))])
print([[c for c in w] for w in words])
print([[i for i in range(n)] for n in xs])
print([[x for x in range(x)] for x in xs])
print([sum(x for x in range(x)) for x in xs])
print([x for x in xs if any(x > 2 for x in range(x))])
