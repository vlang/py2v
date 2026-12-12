module main

import pyrt

type Any = pyrt.Value

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn search(values []Any) {
	println([
		(pyrt.to_int(pyrt.call_method(pyrt.box(values), 'count', [pyrt.box(5)]) or { pyrt.fail(err) })).str(),
		(pyrt.to_int(pyrt.call_method(pyrt.box(values), 'count', [pyrt.box(99)]) or { pyrt.fail(err) })).str(),
	].join(' '))
}

fn main() {
	search([dyn(2), 5, 9].map(Any(it)))
}
