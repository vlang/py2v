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

fn make() int {
	return 1
}

fn check(box fn () int) bool {
	return box() == box()
}

fn main() {
	println(if check(make) { 'True' } else { 'False' })
}
