# Companion of char_name.py: shout() is called with two different characters, so char.upper()
# is translated rather than evaluated during translation.
def shout(char: str) -> str:
    return char.upper() + "!"


print(shout("a"))
print(shout("ß"))
