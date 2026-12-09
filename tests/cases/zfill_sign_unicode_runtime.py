# Companion of zfill_sign_unicode.py: the text is a parameter passed several values, so
# the zfill() calls are translated rather than evaluated during translation.
def fill(text: str) -> None:
    print(text.zfill(5))
    print(text.zfill(2))
    print(text.zfill(-1))


fill("+9")
fill("é")
fill("")
fill("-")
fill("ok")
