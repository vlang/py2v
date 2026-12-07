module main

import arrays

fn neg(a int, b f64) {
	println((-(arrays.max([a, b]) or { panic('!') })).str() + ' ' + (-(arrays.min([b, a]) or { panic('!') })).str())
}

fn main() {
	neg(4, 3.5)
	neg(0, -0.0)
	a := 4
	b := 3.5
	println(-(arrays.max([a, b]) or { panic('!') }))
}
