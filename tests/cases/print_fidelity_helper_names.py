# Functions named like py2v's own f-string and rounding helpers do not collide
# with the helpers that round(x, n) and f-string format specs use.


def rr(x: float, n: int) -> float:
    return round(x, n)


def py2v_format(x: int) -> int:
    return x + 1


def py2v_format_float(x: float) -> float:
    return x + 1.0


def py2v_format_round(x: int) -> int:
    return x + 1


def py2v_format_point(x: int) -> int:
    return x + 1


def py2v_format_trim(x: str) -> str:
    return x + "!"


print(py2v_format(3), py2v_format_float(3.0), py2v_format_round(3), py2v_format_point(3), py2v_format_trim("hi"))
print(rr(3.2, 2), rr(2.675, 2), rr(1250.0, -2))
value = 2.675
print(f"{value:.2f} {rr(value, 1):8.3f}")
