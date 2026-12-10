"""Generate standalone string probes for py2v-regress.sh (run with CPython 3.15)."""
import argparse
import warnings
from pathlib import Path

# Each pair supplies a receiver design and the arguments after the method name.
METHODS = {
    "capitalize": [("hELLO", ""), ("ßİ", "")],
    "casefold": [("Straße", "")], "center": [("é", "5"), ("abc", "6, '🙂'")],
    "count": [("éaba", "'a'"), ("aaa", "'a', -2, 2"), ("abc", "'', 5")],
    "encode": [("é", ""), ("é", "'ascii', 'ignore'"), ("é", "encoding='utf-8'")],
    "endswith": [("éabc", "'bc'"), ("abc", "('x', 'bc')"), ("abc", "'b', -2, -1")],
    "expandtabs": [("é\tb", ""), ("a\tb\n\tb", "3"), ("a\tb", "-1")],
    "find": [("éa", "'a'"), ("aba", "'a', -1"), ("abc", "'', 5")],
    "format": [("{{{}}}", "'hi'"), ("{0!r}", "'é'"), ("{a}", "a='ok'")],
    "format_map": [("{x}!", "{'x': 'ok'}")],
    "index": [("éa", "'a'"), ("aba", "'a', -1"), ("abc", "'x'")],
    "isalnum": [("éⅣ", ""), ("", "")], "isalpha": [("é", ""), ("é", "")],
    "isascii": [("é", ""), ("", "")], "isdecimal": [("٢", ""), ("²", "")],
    "isdigit": [("²", ""), ("Ⅳ", "")], "isidentifier": [("é", ""), ("2x", "")],
    "islower": [("é2", ""), ("2", "")], "isnumeric": [("Ⅳ", ""), ("🙂", "")],
    "isprintable": [("\u00a0", ""), ("", "")], "isspace": [("\u001c\u3000", ""), ("", "")],
    "istitle": [("Hello, World", ""), ("ǅ", "")], "isupper": [("É2", ""), ("2", "")],
    "join": [("🙂", "['a', 'b']"), ("-", "'éx'"), ("-", "[]")],
    "ljust": [("é", "4"), ("é", "4, '🙂'")],
    "lower": [("ΟΣ", ""), ("İ", ""), ("ABC", "")],
    "lstrip": [("  x  ", ""), ("\v\u2003x ", "None"), ("102x012", "'012'"), ("éêx", "'é'")],
    "maketrans": [("", "'ab', 'xy'"), ("", "{'a': 'é'}"), ("", "'a', 'x', 'b'")],
    "partition": [("a:b:c", "':'"), ("abc", "':'")],
    "removeprefix": [("ééx", "'é'"), ("abc", "''")],
    "removesuffix": [("xéé", "'é'"), ("abc", "''")],
    "replace": [("aba", "'a', 'x'"), ("aba", "'a', 'x', 1"), ("aba", "'a', 'x', 0"),
                ("é", "'', 'x', -1"), ("aba", "'a', 'x', count=1")],
    "rfind": [("éa", "'a'"), ("aba", "'a', 0, -1"), ("abc", "'', 5")],
    "rindex": [("éa", "'a'"), ("aba", "'a', 0, -1"), ("abc", "'x'")],
    "rjust": [("é", "4"), ("é", "4, '🙂'")],
    "rpartition": [("a:b:c", "':'"), ("abc", "':'")],
    "rsplit": [(" a  b c ", ""), (" a  b c ", "None, 1"), ("a,,b,c", "',' , -2"),
               ("a,,b,c", "',' , 1"), ("  a  b  ", "maxsplit=0")],
    "rstrip": [("  x  ", ""), (" x\v\u2003", "None"), ("102x012", "'012'"), ("xêé", "'é'")],
    "split": [(" a\u2003b c ", ""), (" a  b c ", "None, 1"), ("a,,b,c", "',' , -2"),
              ("a,,b,c", "',' , 1"), ("  a  b  ", "maxsplit=0"), ("", "','"), ("", "")],
    "splitlines": [("a\r\nb\u2028c\n", ""), ("a\r\nb\u2028c\n", "True"),
                   ("a\rb\v", "keepends=True"), ("", "")],
    "startswith": [("éabc", "'é'"), ("abc", "('x', 'ab')"), ("abc", "'b', -2, -1")],
    "strip": [("  x  ", ""), ("\u001c\u2003x\xa0", "None"), ("0123456789", "'01289'"),
              ("éêxêé", "'é'"), ("🙂é🙂", "'🙂́'"), (" abc ", "''")],
    "swapcase": [("ßΣéA", "")], "title": [("they're bill's", ""), ("ßİ", "")],
    "translate": [("abé", "{97: '🙂', 98: None}")],
    "upper": [("Straße", ""), ("é🙂", ""), ("abc", "")],
    "zfill": [("-é", "5"), ("+abc", "2"), ("é", "-1"), ("", "3")],
}

ORIGINS = ("literal", "local", "parameter", "field", "result", "fstring",
           "empty", "unicode", "combining", "emoji", "import")
FLOWS = ("direct", "branch", "loop", "handler", "rebind")
CONSUMERS = ("print", "compare", "store", "return", "iterate", "call", "format")


def program(value, expression, origin, flow, consumer, shared, shadow):
    top = []
    setup = []
    source = repr(value)
    receiver = source
    if shadow:
        top += ["def py2v_unsupported_str_identity() -> str:", "    return 'mine'",
                "def py2v_trim_chars() -> str:", "    return 'mine'"]
    if origin == "local":
        setup += [f"s = {source}"]
        receiver = "s"
    elif origin == "parameter":
        receiver = "s"
    elif origin == "field":
        top += ["class Holder:", "    def __init__(self):", f"        self.text: str = {source}"]
        setup += ["holder = Holder()"]
        receiver = "holder.text"
    elif origin == "result":
        top += ["def make_text() -> str:", f"    return {source}"]
        receiver = "make_text()"
    elif origin == "fstring":
        receiver = f'f"{{{source}}}"'
    elif origin == "import":
        # math.pi is stable and this expression produces the same receiver.
        top += ["from math import pi"]
        receiver = f"({source} if pi > 0 else '')"
    if shared:
        setup += [f"original = {receiver}", "alias = original"]
        receiver = "alias"
    expr = expression(receiver)
    if consumer == "compare":
        body = [f"print({expr} == None)"]
    elif consumer == "store":
        body = [f"slot = [{expr}]", "print(slot[0])"]
    elif consumer == "return":
        top += ["def show(value):", "    return value"]
        body = [f"print(show({expr}))"]
    elif consumer == "iterate":
        body = [f"for item in {expr}:", "    print(item)"]
    elif consumer == "call":
        body = [f"print(bool({expr}))"]
    elif consumer == "format":
        body = [f'print("value={{}}".format({expr}))']
    else:
        body = [f"print({expr})"]
    if flow == "branch":
        body = ["if len('x') == 1:"] + ["    " + line for line in body]
    elif flow == "loop":
        body = ["for _ in range(1):"] + ["    " + line for line in body]
    elif flow == "handler":
        body = ["try:", "    raise ValueError()", "except ValueError:"] + [
            "    " + line for line in body]
    elif flow == "rebind":
        setup += ["alternate = 'different'", f"alternate = {receiver}"]
        body = [line.replace(expr, expression("alternate")) for line in body]
    body = setup + body
    if origin == "parameter":
        top += ["def run(s: str):"] + ["    " + line for line in body]
        body = [f"run({source})"]
    return "\n".join(top + body) + "\n"


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    public = {name for name in dir(str) if not name.startswith("_")}
    assert public == METHODS.keys(), (public - METHODS.keys(), METHODS.keys() - public)

    def emit(name, source):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            compile(source, name, "exec")
        (directory / (name + ".py")).write_text(source, encoding="utf-8")

    def matrix(name, value, expression, index):
        for i, origin in enumerate(ORIGINS):
            flow = FLOWS[(i + index) % len(FLOWS)]
            consumer = CONSUMERS[(i + index) % len(CONSUMERS)]
            sample = {"empty": "", "unicode": "ßéx\u2003", "combining": "éx́",
                      "emoji": "🙂x🙂"}.get(origin, value)
            emit(f"{name}_{origin}_{flow}_{consumer}",
                 program(sample, expression, origin, flow, consumer, i in (1, 4), i == 6))

    for method, forms in METHODS.items():
        for i, (value, args) in enumerate(forms):
            expression = lambda s: f"{s}.{method}({args})"
            emit(f"method_{method}_{i:02}_baseline", program(
                value, expression, "literal", "direct", "print", False, False))
        for i, origin in enumerate(ORIGINS):
            index = i % len(forms)
            value, args = forms[index]
            expression = lambda s: f"{s}.{method}({args})"
            flow = FLOWS[(i + index) % len(FLOWS)]
            consumer = CONSUMERS[(i + index) % len(CONSUMERS)]
            value = {"empty": "", "unicode": "ßéx\u2003", "combining": "éx́",
                     "emoji": "🙂x🙂"}.get(origin, value)
            emit(f"method_{method}_{index:02}_{origin}_{flow}_{consumer}",
                 program(value, expression, origin, flow, consumer, i in (1, 4), i == 6))

    conversions = {name: (lambda s, name=name: f"{name}({s})") for name in
                   ("list", "tuple", "set", "sorted", "reversed", "enumerate", "dict.fromkeys")}
    for name, convert in conversions.items():
        operations = {"raw": convert, "str": lambda s: f"str({convert(s)})",
                      "repr": lambda s: f"repr({convert(s)})", "in": lambda s: f"'é' in {convert(s)}",
                      "slice": lambda s: f"{convert(s)}[::-2]", "repeat": lambda s: f"{convert(s)} * 2",
                      "percent": lambda s: f"'%s' % ({convert(s)},)",
                      "format": lambda s: f"'{{}}'.format({convert(s)})",
                      "iterate": lambda s: f"{convert(s)}"}
        # Avoid unstable memory addresses when an iterator is displayed.
        if name in ("reversed", "enumerate"):
            for unsafe in ("raw", "str", "repr", "percent", "format"):
                operations[unsafe] = lambda s, unsafe=unsafe: (
                    f"' object at ' in {unsafe if unsafe in ('str', 'repr') else 'str'}({convert(s)})")
        for i, (operation, expr) in enumerate(operations.items()):
            label = f"convert_{name.replace('.', '_')}_{operation}"
            emit(label + "_baseline", program("éaé🙂", expr, "literal", "direct",
                                                "iterate" if operation == "iterate" else "print",
                                                False, False))
            origin = ORIGINS[(i + 1) % len(ORIGINS)]
            emit(label + "_context", program("éaé🙂", expr, origin, FLOWS[i % len(FLOWS)],
                                               "iterate" if operation == "iterate" else "print",
                                               i == 1, i == 2))
    for i, (name, expr) in enumerate({
        "is": lambda s: f'{s} is "".join(list({s}))',
        "is_not": lambda s: f'{s} is not "".join(list({s}))',
        "alias": lambda s: f'{s} is {s}',
        "none": lambda s: f'{s} is None',
        "in": lambda s: f"'é' in {s}", "slice": lambda s: f"{s}[::-2]",
        "repeat": lambda s: f"{s} * 2", "percent": lambda s: f"'%s' % {s}",
        "format": lambda s: f"'{{}}'.format({s})",
    }.items()):
        matrix("op_" + name, "éaé🙂", expr, i)
    emit("brief_identity", 's = "0123"\nprint(s is "".join(list(s)))\n')
    emit("brief_tuple", 'print(tuple("0123"))\n')
    emit("shadow_tuple", 'def tuple(s: str) -> str:\n    return s\nprint(tuple("0123"))\n')
    emit("shadow_strip", 'class Text:\n    def strip(self, s: str) -> str:\n'
         '        return s\nprint(Text().strip("0123"))\n')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    generate(parser.parse_args().directory)
