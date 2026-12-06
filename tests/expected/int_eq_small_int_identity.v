module main

import pyrt

type Any = pyrt.Value

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(0))
}

fn same(a Any, b Any) bool {
	return pyrt.same_object(pyrt.box(a), b)
}

fn main() {
	println((if same(dyn(1), 1) { 'True' } else { 'False' }).str() + ' ' + (if same(dyn(1), true) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if same(dyn(1), 1.0) { 'True' } else { 'False' }).str())
	println((if same(dyn(-5), -5) { 'True' } else { 'False' }).str() + ' ' + (if same(dyn(256), 256) {
		'True'
	} else {
		'False'
	}).str())
}
