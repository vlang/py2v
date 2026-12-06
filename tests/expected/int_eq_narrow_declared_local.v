module main

import pyrt

type Any = pyrt.Value

fn add_three(value Any) Any {
	return pyrt.plus(value, pyrt.box(3))
}

fn check(value Any) {
	mut items := []Any{}
	items << value
	println(if (pyrt.item_in(pyrt.box(5), pyrt.box(items)) or { pyrt.fail(err) }) {
		'True'
	} else {
		'False'
	})
}

fn main() {
	check(add_three(2))
}
