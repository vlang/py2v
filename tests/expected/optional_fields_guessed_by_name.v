module main

import pyrt

type Any = pyrt.Value

pub struct Cell {
pub mut:
	value          int
	left           Any
	right          Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Cell) py2v_equal1(b Cell) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Cell) == (b Cell) bool {
	return a.py2v_equal1(b)
}

fn (mut self Cell) init(value int) {
	self.value = value
	self.left = none
	self.right = pyrt.none_
}

fn main() {
	mut cell := py2v_unsupported_init_cell_unknown_field_type_left_1()
	cell.left = py2v_unsupported_init_cell_unknown_field_type_left_2()
	cell.right = py2v_unsupported_init_cell_unknown_field_type_left_3()
	println((cell.left.value).str() + ' ' + (pyrt.str((pyrt.getattr(pyrt.box(cell.right), 'value') or { pyrt.fail(err) }))).str())
}
