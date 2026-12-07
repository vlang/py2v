d1 = {"a": [1, 2]}
a1 = d1["a"]
print(str(a1.pop(0)))

d2 = {"a": [1, 2]}
a2 = d2["a"]
print(a2.pop(0), True)

d3 = {"a": [1, 2]}
a3 = d3["a"]
print(a3.pop(0), 1 == 1)

d4 = {"a": [1, 2]}
a4 = d4["a"]
print(a4.pop(0), d4.get("b", []))

d5 = {"a": [1, 2]}
a5 = d5["a"]
print(sum([a5.pop(0), 99]))

d6 = {"a": [1, 2]}
a6 = d6["a"]
print(d6["a"][0], a6.pop(0))

d7 = {"a": [1, 2]}
a7 = d7["a"]
print(a7.pop(0), len({"a": 1}))

d8 = {"a": [1, 2]}
a8 = d8["a"]
print("ok:" + str(a8.pop(0)))

native = [1, 2]
print(sum([native.pop(0), 99]))

shared = [1, 2]
shared_alias = shared
print(str(shared.pop(0)))

bool_true = [11, 22, 33]
print(bool_true.pop(True))
bool_false = [4, 5, 6]
print(bool_false.pop(False), bool_false)

ordered = [10, 20, 30]
print(ordered.pop(0), ordered.pop(0), ordered)
