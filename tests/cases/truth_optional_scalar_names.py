from __future__ import annotations


class Settings:
    def __init__(self) -> None:
        self.level: int | None = None
        self.name: str | None = None
        self.tags: list[str] | None = None
        self.scale: float | None = None


def level_text(level: int | None) -> str:
    if level:
        return f"level {level + 1}"
    if not level:
        return "no level"
    return "unreachable"


def name_text(name: str | None) -> str:
    return name.upper() if name else "anonymous"


def tags_text(tags: list[str] | None) -> str:
    if tags and tags[0] != "skip":
        return ",".join(tags)
    return "untagged"


def countdown(start: int | None) -> list[int]:
    seen: list[int] = []
    value = start
    while value:
        seen.append(value)
        value = value - 1 if value > 1 else None
    return seen


def describe(settings: Settings) -> str:
    parts = []
    if settings.level:
        parts.append("level")
    if not settings.name:
        parts.append("unnamed")
    if settings.tags:
        if settings.level:
            parts.append("tagged+level")
    parts.append("scaled" if settings.scale else "unscaled")
    return " ".join(parts)


def main() -> None:
    print(f"{level_text(None)}, {level_text(0)}, {level_text(4)}")
    print(f"{name_text(None)} {name_text('')} {name_text('ann')}")
    empty: list[str] = []
    skip: list[str] = ["skip"]
    pair: list[str] = ["a", "b"]
    print(f"{tags_text(None)} {tags_text(empty)} {tags_text(skip)} {tags_text(pair)}")
    print(f"{countdown(None)} {countdown(0)} {countdown(3)}")
    settings = Settings()
    print(describe(settings))
    settings.level = 0
    settings.name = ""
    settings.tags = []
    settings.scale = 0.0
    print(describe(settings))
    settings.level = 2
    settings.name = "x"
    settings.tags = ["t"]
    settings.scale = 0.5
    print(describe(settings))
    print(f"{checked(3)} {checked(-1)}")


def checked(given: int) -> int:
    local = given if given > 0 else None
    if local is None:
        return 0
    assert local
    return local + 1


main()
