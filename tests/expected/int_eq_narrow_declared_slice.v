module main

import pyrt

type Any = pyrt.Value

fn add_three(value Any) Any {
	return pyrt.plus(value, pyrt.box(3))
}

fn same_prefix(left []Any, right []Any) bool {
	return pyrt.eq(pyrt.box(left[..1]), pyrt.box(right[..1]))
}

fn main() {
	println(if same_prefix([add_three(2), 9].map(Any(it)), [5, 7].map(Any(it))) {
		'True'
	} else {
		'False'
	})
}
