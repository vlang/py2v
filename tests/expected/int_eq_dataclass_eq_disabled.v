module main

import pyrt

type Any = pyrt.Value

pub struct Cell {
pub mut:
	value          Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Cell) py2v_equal1(b Cell) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Cell) == (b Cell) bool {
	return a.py2v_equal1(b)
}

fn check(left Cell, alias Cell) {
	println((if left.py2v_equal1(alias) { 'True' } else { 'False' }).str() + ' ' + (if left.py2v_equal1(Cell{
		value: 5
	}) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if !left.py2v_equal1(Cell{
		value: 5
	}) {
		'True'
	} else {
		'False'
	}).str())
}

fn main() {
	left := Cell{
		value: 5
	}
	check(left, left)
}
