# A dict or list of bools that also holds strs shows each str as repr() does, quoted.


def summary(state: dict[str, bool]) -> str:
    return "state " + str(state)


marks = {"it's": True, 'say "hi"': False, "back\\slash": True}
print(str(marks))
print(f"{marks}", "%s" % (marks,))
print(summary({"on": True}))
groups: dict[str, list[bool]] = {"a": [True], "b": [], "c": [False, True]}
print(str(groups), f"{groups!r}")
print(str({w: len(w) > 1 for w in ["x", "yy"]}))
