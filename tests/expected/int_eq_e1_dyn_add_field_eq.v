module main

import pyrt

type Any = pyrt.Value

pub struct Cell {
pub mut:
	value Any
}

pub fn (a Cell) py2v_equal1(b Cell) bool {
	return pyrt.eq(a.value, b.value)
}

pub fn (a Cell) == (b Cell) bool {
	return a.py2v_equal1(b)
}

fn f(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn main() {
	println(if Cell{
		value: f(2)
	}.py2v_equal1(Cell{
		value: 5
	}) {
		'True'
	} else {
		'False'
	})
}
