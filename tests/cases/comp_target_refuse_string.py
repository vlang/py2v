# A str is not a list: its items are characters, not bytes. Not rewritten.
def disarium(number: int) -> bool:
    digits = str(number)
    return sum(int(d) ** (i + 1) for i, d in enumerate(digits)) == number


print(disarium(89), disarium(90))
