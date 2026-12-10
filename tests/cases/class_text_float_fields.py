"""The text of dataclass and NamedTuple float fields whose values the file shows are floats,
and of a float field an int may reach, whose value printed here is not integral."""

from dataclasses import dataclass
from typing import NamedTuple


@dataclass
class Reading:
    label: int
    value: float
    scale: float = 1.0

    def doubled(self) -> float:
        return self.value * 2


class Span(NamedTuple):
    low: float
    high: float


@dataclass
class Gauge:
    level: float


@dataclass
class Price:
    amount: float


def reading_of(volts: float, amps: float) -> Reading:
    return Reading(1, volts * amps)


def span_of(width: float) -> Span:
    start = 0.5
    return Span(start, start + width)


if __name__ == "__main__":
    base = 6.0
    print(Reading(2, base), Reading(3, 2.0, scale=10.0))
    print(reading_of(2.0, 3.0), [reading_of(amps=4.0, volts=1.5)])
    print(span_of(2.0), [span_of(width=1.0)])
    g = Gauge(1.0)
    g.level += 1
    g.level = g.level / 4
    print(g, Gauge(0.5 * 4))
    prices = [Price(2.25), Price(3), Price(float("inf"))]
    print(prices[0], prices[2], prices[0] == Price(2.25))
