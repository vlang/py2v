module main

import pyrt

type Any = pyrt.Value

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn check(x Any, y Any, z Any) bool {
	return pyrt.eq(x, y) && !pyrt.eq(y, z)
}

fn main() {
	println([(if check(dyn(2), 5, 6) { 'True' } else { 'False' }).str(),
		(if check(dyn(2), 5, 5) { 'True' } else { 'False' }).str()].join(' '))
}
