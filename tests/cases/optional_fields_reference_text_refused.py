from __future__ import annotations


class Bare:
    def __init__(self, key: int) -> None:
        self.key = key
        self.other: Bare | None = None


class Labeled:
    def __init__(self, label: str) -> None:
        self.label = label
        self.next: Labeled | None = None

    def __repr__(self) -> str:
        return f"Labeled({self.label!r})"


bare = Bare(1)
print(bare.key, bare)
labeled = Labeled("a")
print(labeled.label, labeled, str(labeled))
