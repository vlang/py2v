module main

import pyrt

type Any = pyrt.Value

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn pair(x Any) []Any {
	return [x, 9]
}

fn check(a []Any, b []Any) {
	println((if pyrt.eq(pyrt.box(a), pyrt.box(b)) { 'True' } else { 'False' }).str() + ' ' + (if !pyrt.eq(pyrt.box(a), pyrt.box(b)) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if pyrt.eq(pyrt.box(a), pyrt.box([5, 9])) { 'True' } else { 'False' }).str() + ' ' + (if !pyrt.eq(pyrt.box(a), pyrt.box([
		5,
		9,
	])) {
		'True'
	} else {
		'False'
	}).str())
}

fn main() {
	check(pair(dyn(2)), pair(5))
}
