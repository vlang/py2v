def mass(moles: float) -> float:
    return float(f"{moles * 6.022e23:.4e}")


def rounded(x: float) -> float:
    return float(f"{x:.3f}") + float(f"{x:+.2e}")


if __name__ == "__main__":
    print(mass(4.0), mass(0.5))
    print(rounded(2.0 / 3.0), rounded(-1234.5678))
