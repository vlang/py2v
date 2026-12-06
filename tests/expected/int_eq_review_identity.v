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

fn main() {
	a := Cell{
		value: 1
	}
	b := Cell{
		value: true
	}
	c := Cell{
		value: 1.0
	}
	println((if a.value == b.value { 'True' } else { 'False' }).str() + ' ' + (if a.value == c.value {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if a.value != b.value { 'True' } else { 'False' }).str())
}
