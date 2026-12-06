module main

import pyrt

type Any = pyrt.Value

pub struct Base {
pub mut:
	x__ Any
}

pub fn (a Base) py2v_equal1(b Base) bool {
	return pyrt.eq(a.x__, b.x__)
}

pub fn (a Base) == (b Base) bool {
	return a.py2v_equal1(b)
}

fn (self Base) x_() Any {
	return self.x__
}

pub struct Sub {
	Base
pub mut:
	y int
}

pub fn (a Sub) py2v_equal1(b Sub) bool {
	return pyrt.eq(a.x__, b.x__) && a.y == b.y
}

pub fn (a Sub) == (b Sub) bool {
	return a.py2v_equal1(b)
}

fn main() {
	println(if Sub{
		y:    2
		Base: Base{ x__: 1 }
	} == Sub{
		y:    2
		Base: Base{ x__: 1 }
	} {
		'True'
	} else {
		'False'
	})
}
