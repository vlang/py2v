class Holder:
    def __init__(self):
        self.template: str = "{{{}}}"


holder = Holder()
print(holder.template.format("é"))

template = "{0!r}"
print(template.format("é"))

capital = "İ"
print(capital.lower())
print(f"{'value={}' }".format("".encode()))


def show_named(template: str):
    alternate = "unused"
    alternate = template
    return alternate.format(name="🙂")


print(show_named("hello {name}"))
print(f"{'éaé🙂'}"[::-2])
