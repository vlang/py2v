def f(n: int) -> int | None:
    return n if n else None


print('%d' % f(3), '%i' % f(42), '%d' % f(-7))
print('%05d' % f(3), '%r' % f(0))
print('%d items, %i left' % (f(3), f(4)), '%d.' % f(5))
