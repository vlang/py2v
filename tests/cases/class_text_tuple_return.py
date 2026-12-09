"""A function declared `-> tuple` that returns instances of one NamedTuple."""

from typing import NamedTuple


class Result(NamedTuple):
    name: str
    value: float


class Count(NamedTuple):
    name: str
    n: int


def power_of(voltage: float, current: float) -> tuple:
    return Result("power", voltage * current)


def electric_power(voltage: float, current: float, power: float) -> tuple:
    if (voltage, current, power).count(0) != 1:
        raise ValueError("Exactly one argument must be 0")
    elif power < 0:
        raise ValueError("Power cannot be negative in any electrical/electronics system")
    elif voltage == 0:
        return Result("voltage", power / current)
    elif current == 0:
        return Result("current", power / voltage)
    elif power == 0:
        return Result("power", float(round(abs(voltage * current), 2)))
    else:
        raise AssertionError


def dc_current(im: float) -> tuple:
    return Result("Idc", 2 * im * 0.318)


def count(words: list[str]) -> tuple:
    return Count("words", len(words))


if __name__ == "__main__":
    print(power_of(2.0, 3.0))
    print(electric_power(voltage=0, current=2, power=5))
    print(electric_power(voltage=2, current=2, power=0))
    print(electric_power(voltage=-2, current=3, power=0))
    print(electric_power(voltage=2.2, current=2.2, power=0))
    print(electric_power(current=0, power=6, voltage=2))
    print(dc_current(im=2), dc_current(im=0))
    print(dc_current(10).name, dc_current(10).value)
    print(f"{count(['a', 'b'])} has {count(['a']).n}")
    print(str(count([])) + "!")
    try:
        print(electric_power(voltage=2, current=4, power=2))
    except ValueError as e:
        print("ValueError:", e)
