module main

import pyrt

type Any = pyrt.Value

fn check(xs []Any) bool {
	return xs == [true, 2]
}

fn main() {
	mut xs := []Any{}
	xs << true
	xs << 2
	println(if check(xs) { 'True' } else { 'False' })
}
