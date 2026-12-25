words = ["one", "two"]
try:
    print("-".join(words, words))
except TypeError:
    print("extra")
