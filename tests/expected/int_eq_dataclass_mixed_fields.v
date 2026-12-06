module main

import pyrt

type Any = pyrt.Value

pub struct Cell {
pub mut:
	value Any
	label string
}

pub fn (a Cell) py2v_equal1(b Cell) bool {
	return pyrt.eq(a.value, b.value) && a.label == b.label
}

pub fn (a Cell) == (b Cell) bool {
	return a.py2v_equal1(b)
}

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn check(left Cell, same Cell, different Cell) {
	println((if left.py2v_equal1(same) { 'True' } else { 'False' }).str() + ' ' + (if left.py2v_equal1(different) {
		'True'
	} else {
		'False'
	}).str())
}

fn main() {
	check(Cell{
		value: dyn(2)
		label: 'x'
	}, Cell{
		value: 5
		label: 'x'
	}, Cell{
		value: 5
		label: 'y'
	})
}
