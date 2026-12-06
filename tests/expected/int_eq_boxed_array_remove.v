module main

import pyrt

type Any = pyrt.Value

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn check(mut values []Any) {
	pyrt.remove_value(mut values, pyrt.box(5)) or { pyrt.fail(err) }
	println((values.len).str() + ' ' + (if (pyrt.item_in(pyrt.box(7), pyrt.box(values)) or { pyrt.fail(err) }) {
		'True'
	} else {
		'False'
	}).str())
}

fn main() {
	mut values := [dyn(2), 7]
	check(mut values)
}
