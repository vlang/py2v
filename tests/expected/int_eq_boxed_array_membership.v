module main

import pyrt

type Any = pyrt.Value

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn search(values []Any) {
	println((if (pyrt.item_in(pyrt.box(5), pyrt.box(values)) or { pyrt.fail(err) }) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if !(pyrt.item_in(pyrt.box(5), pyrt.box(values)) or { pyrt.fail(err) }) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if !(pyrt.item_in(pyrt.box(99), pyrt.box(values)) or { pyrt.fail(err) }) {
		'True'
	} else {
		'False'
	}).str())
}

fn main() {
	search([dyn(2), 9].map(Any(it)))
}
