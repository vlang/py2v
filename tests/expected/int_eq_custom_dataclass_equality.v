module main

import pyrt

type Any = pyrt.Value

pub struct Cell {
pub mut:
	value Any
}

fn (mut self Cell) init(value Any) {
	self.value = value
}

fn (self Cell) == (other Cell) bool {
	return !(pyrt.eq(self.value, other.value))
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
	println([
		(if py2v_new_cell(dyn(2)) == py2v_new_cell(5) { 'True' } else { 'False' }).str(),
		(if py2v_new_cell(dyn(2)) != py2v_new_cell(5) { 'True' } else { 'False' }).str(),
	].join(' '))
}
