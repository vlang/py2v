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

fn (mut self Cell) init(value Any) {
	self.value = value
}

pub fn py2v_new_cell(value Any) Cell {
	mut py2v_instance := Cell{}
	py2v_instance.init(value)
	return py2v_instance
}

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn main() {
	left := py2v_new_cell(dyn(2))
	alias := left
	println((if left.py2v_equal1(alias) { 'True' } else { 'False' }).str() + ' ' + (if left != py2v_new_cell(dyn(2)) {
		'True'
	} else {
		'False'
	}).str())
	println([
		(if py2v_new_cell(dyn(2)) == py2v_new_cell(5) { 'True' } else { 'False' }).str(),
		(if [py2v_new_cell(dyn(2))] == [py2v_new_cell(5)] { 'True' } else { 'False' }).str(),
	].join(' '))
}
