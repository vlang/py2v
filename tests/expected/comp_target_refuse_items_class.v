module main

import pyrt

type Any = pyrt.Value

pub struct Bag {
}

fn (self Bag) items() []Any {
	return [['a', 1], ['b', 2]]
}

fn main() {
	bag := Bag{}
	println(bag.items().map(k.repeat(v_)))
}
