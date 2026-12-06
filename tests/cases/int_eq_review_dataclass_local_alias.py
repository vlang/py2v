from dataclasses import dataclass
from typing import Any

@dataclass(eq=0)
class ZeroEq:
    value: Any

def same_zero_eq(left: ZeroEq, right: ZeroEq) -> bool:
    return left == right

def make_local():
    from dataclasses import dataclass as dc

    @dc
    class Local:
        value: Any

    return Local(5) == Local(5)

if __name__ == "__main__":
    print(same_zero_eq(ZeroEq(5), ZeroEq(5)), make_local())
