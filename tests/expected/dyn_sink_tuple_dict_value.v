module main

import pyrt

type Any = pyrt.Value

fn pairs() [][2]int {
	mut out := []Any{}
	out << pyrt.box([2, 3])
	out << pyrt.box([1, 4])
	return out
}

fn main() {
	items := map[string]Any{
		'k': pyrt.box(pairs())
	}
	println(pyrt.str(pyrt.box(items)))
}
