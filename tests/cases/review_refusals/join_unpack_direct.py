def more() -> dict[str, int]:
    print("more")
    return {"b": 2}


print("|".join({"a": 1, **more(), "c": 3}))
