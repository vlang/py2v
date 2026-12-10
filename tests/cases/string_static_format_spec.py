template = "{:>5}"
print(template.format("x"))
numbered = "n={}"
print(numbered.format(7))
row = "{:08.3f}|{!r:>4}|{}|{:^7,}"
print(row.format(2.5, "é", True, 12345))
