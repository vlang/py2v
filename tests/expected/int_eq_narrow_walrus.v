module main

import pyrt

type Any = pyrt.Value

fn check(items []Any) {
	report := fn () {
		items := 7
		if items > 0 {
			println(items)
		}
	}
	report()
	println(if (5 in items) { 'True' } else { 'False' })
}

fn main() {
	check([5].map(Any(it)))
}
