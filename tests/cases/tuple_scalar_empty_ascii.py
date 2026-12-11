empty = ()
print(empty, str(empty), repr(empty), f"{empty!r}", "%s" % (empty,))
print("{}".format(empty))
created = tuple()
print(created, repr(tuple()))

labels = ("café", "☃", "🙂", "both'\"", "\u2028")
print(f"{labels!a}")
print(f"{[labels]!a}")
