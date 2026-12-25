def more() -> dict[str, int]:
    print("more")
    return {"b": 2}


def labels(items: dict[str, int]) -> str:
    return "|".join(items)


print(labels({"a": 1, **more(), "c": 3}))
