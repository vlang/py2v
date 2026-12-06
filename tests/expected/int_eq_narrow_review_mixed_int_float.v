module main

import pyrt

type Any = pyrt.Value

fn check(xs []Any) bool {
	return xs == [1, 2.5]
}

fn main() {
	mut xs := []Any{}
	xs << 1
	xs << 2.5
	println(if check(xs) { 'True' } else { 'False' })
}
