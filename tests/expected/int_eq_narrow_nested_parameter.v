module main

import pyrt

type Any = pyrt.Value

fn check(items []Any) {
	report := fn (items int) {
		println(items)
	}
	report(7)
	println(if (5 in items) { 'True' } else { 'False' })
}

fn main() {
	check([5].map(Any(it)))
}
