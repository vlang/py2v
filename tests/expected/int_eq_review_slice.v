module main

import pyrt

type Any = pyrt.Value

fn same_prefix(a []Any, b []Any) bool {
	return pyrt.eq(pyrt.box(a[..1]), pyrt.box(b[..1]))
}

fn main() {
	println(if same_prefix([1, 2].map(Any(it)), [1, 3].map(Any(it))) { 'True' } else { 'False' })
}
