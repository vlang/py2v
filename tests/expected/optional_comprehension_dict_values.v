module main

import pyrt

type Any = pyrt.Value

fn f(n int) ?int {
	return if n != 0 { n } else { none }
}

fn main() {
	items := map[string]Any{
		'a': pyrt.box(f(1))
		'b': pyrt.box(f(0))
	}
	println(pyrt.str(pyrt.box(items.values().map(it))))
	more := map[string]Any{
		'x': pyrt.box(f(2))
		'y': pyrt.box(f(0))
		'z': pyrt.box(f(5))
	}
	println(pyrt.str(pyrt.box(more.values().map(it))))
}
