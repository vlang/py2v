def recv() -> str:
    print("recv")
    return "éa"


def needle() -> str:
    print("needle")
    return "é"


def start() -> int:
    print("start")
    return 0


print(recv().startswith(needle(), start()))
print(recv().endswith(needle()))
print(recv().startswith(("x", "é"), start()))
