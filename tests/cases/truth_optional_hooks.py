from __future__ import annotations


class Bag:
    def __init__(self, size: int) -> None:
        self.size = size
        self.inner: Bag | None = None

    def __len__(self) -> int:
        return self.size


class Flag:
    def __init__(self, on: bool) -> None:
        self.on = on
        self.other: Flag | None = None

    def __bool__(self) -> bool:
        return self.on


def bag_state(bag: Bag | None) -> str:
    return "full" if bag else "empty"


def flag_state(flag: Flag | None) -> str:
    if not flag:
        return "off"
    return "on"


def make_bag(size: int) -> Bag | None:
    return Bag(size) if size >= 0 else None


def main() -> None:
    print(f"{bag_state(Bag(0))} {bag_state(Bag(2))} {bag_state(None)}")
    print(f"{flag_state(Flag(False))} {flag_state(Flag(True))} {flag_state(None)}")
    bag = Bag(1)
    bag.inner = Bag(0)
    print(f"{'inner' if bag.inner else 'no inner'} {'made' if make_bag(0) else 'not made'}")
    chosen = make_bag(3) and make_bag(0)
    print(f"{(bag.inner or Bag(5)).size} {'none' if chosen is None else 'bag'}")


main()
