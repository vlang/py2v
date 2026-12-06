module main

import pyrt

type Any = pyrt.Value

fn singleton(item Any) []Any {
	return [item]
}

fn check(mut items []Any) {
	report := fn () {
		for items in [7, 8] {
			println(items)
		}
	}
	report()
	println(if (5 in items) { 'True' } else { 'False' })
}

fn main() {
	mut values := singleton(5)
	check(mut values)
}
