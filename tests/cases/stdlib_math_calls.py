from math import ceil as round_up, fabs, trunc
import math as m


def close(x: float, y: float) -> bool:
    from math import isclose

    print(isclose(x, y, abs_tol=0.25, rel_tol=0.0))
    return m.isclose(x, y)


def py2v_math_ceil(x: int) -> int:
    return x + 100


print(round_up(7 / 2) + 1, trunc(-1.9), fabs(-1.5), py2v_math_ceil(1))
print(round_up(9007199254740993), close(1.0, 1.2))
