import math
from math import isclose


def near(a: float, b: float, tolerance: float) -> bool:
    return math.isclose(a, b, rel_tol=tolerance)


def main() -> None:
    inf = float("inf")
    nan = float("nan")
    small: int = 3
    wide: int = 10**12
    # Default tolerances: rel_tol=1e-9, abs_tol=0.0.
    print(math.isclose(1.0, 1.0 + 1e-10), math.isclose(1.0, 1.0001))
    print(math.isclose(0.1 + 0.2, 0.3), isclose(2.0, 2.0000001))
    # Integer, mixed and bool operands are read as floats.
    print(math.isclose(small, 3), math.isclose(small, 3.0000000001), math.isclose(1, 2))
    print(math.isclose(wide, wide + 1), math.isclose(wide, 10**12 + 10**4))
    print(math.isclose(True, 1.0), isclose(False, 1e-12, abs_tol=1e-9), isclose(small == 3, 1))
    # Exact equality holds even with zero tolerances.
    print(math.isclose(5, 5, rel_tol=0.0), math.isclose(0.0, -0.0, rel_tol=0.0))
    # Custom tolerances, in either keyword order.
    print(math.isclose(100, 101, rel_tol=0.01), math.isclose(100.0, 102.0, rel_tol=0.01))
    print(isclose(1.0, 1.2, abs_tol=0.25), isclose(1.0, 1.3, abs_tol=0.25, rel_tol=0.0))
    print(math.isclose(10.0, 11.0, rel_tol=0.05, abs_tol=1.0), near(1.0, 1.05, 0.1))
    # Near zero a relative tolerance never helps; an absolute one does.
    print(math.isclose(1e-12, 0.0), math.isclose(1e-12, 0.0, abs_tol=1e-9))
    print(isclose(-1e-10, 1e-10, rel_tol=0.5), isclose(-1e-10, 1e-10, abs_tol=1e-9))
    # Infinities are only close to themselves, whatever the tolerance.
    print(math.isclose(inf, inf), math.isclose(-inf, -inf), math.isclose(inf, -inf))
    print(math.isclose(inf, 1e308, abs_tol=inf), isclose(-inf, -1e308, rel_tol=1.0))
    # NaN is close to nothing, and a NaN tolerance only admits exact equality.
    print(math.isclose(nan, nan), isclose(nan, 1.0, abs_tol=inf))
    print(math.isclose(1.0, 1.0, rel_tol=nan), math.isclose(1.0, 1.1, rel_tol=nan, abs_tol=nan))
    pairs = [(1.0, 1.0 + 1e-12), (1.0, 1.1), (-2.5, -2.5)]
    for a, b in pairs:
        print(isclose(a, b))


main()
