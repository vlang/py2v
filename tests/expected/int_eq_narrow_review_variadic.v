module main

import pyrt

type Any = pyrt.Value

pub struct Box {
pub mut:
	x Any
}

pub fn (a Box) py2v_equal1(b Box) bool {
	return pyrt.eq(a.x, b.x)
}

pub fn (a Box) == (b Box) bool {
	return a.py2v_equal1(b)
}

fn check(args ...Box) bool {
	return args == args
}

fn main() {
	println(if check(Box{
		x: 1
	}, Box{
		x: 2
	}) {
		'True'
	} else {
		'False'
	})
}
