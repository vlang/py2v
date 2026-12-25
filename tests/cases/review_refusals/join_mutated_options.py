options: dict[str, str] = {}
options["item"] = "extra"
words = ["east", "west"]
try:
    print("|".join(words, **options))
except TypeError:
    print("mutated")
