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
	println(if pairs() == [[2, 3], [1, 4]] { 'True' } else { 'False' })
	println(if pairs() == [[2, 3], [1, 4]] { 'True' } else { 'False' })
}
