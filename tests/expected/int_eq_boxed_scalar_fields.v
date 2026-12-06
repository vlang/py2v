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

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn check(actual Cell, expected Cell, one Cell) {
	println(if pyrt.eq(actual.value, expected.value) { 'True' } else { 'False' })
	println((if pyrt.eq(one.value, pyrt.box(true)) { 'True' } else { 'False' }).str() + ' ' + (if pyrt.eq(one.value, pyrt.box(1.0)) {
		'True'
	} else {
		'False'
	}).str())
	println(if !pyrt.eq(actual.value, pyrt.box(5)) { 'True' } else { 'False' })
}

fn main() {
	check(Cell{
		value: dyn(2)
	}, Cell{
		value: 5
	}, Cell{
		value: dyn(-2)
	})
}
