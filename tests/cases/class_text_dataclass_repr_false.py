from dataclasses import dataclass, field


@dataclass
class P:
    x: int
    hidden: int = field(repr=False, default=9)


print(P(1))
print(P(2, 5))
