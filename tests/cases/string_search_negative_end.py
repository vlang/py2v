s = "abc"
print(s.find("", 0, -100))
print(s.rfind("", 0, -100))
print(s.count("", 0, -100))
print(s.startswith("", 0, -100), s.endswith("", -100, -100))
print(s.find("", -100, -2), s.rfind("", 1, -5), s.count("", 2, -3))
print("éàü".rfind("", -1, -9), "éàü".count("é", -9, -2))
