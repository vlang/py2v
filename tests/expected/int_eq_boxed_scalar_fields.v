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

fn main() {
	println(if pyrt.eq(Cell{
		value: dyn(2)
	}.value, Cell{
		value: 5
	}.value) {
		'True'
	} else {
		'False'
	})
	println((if pyrt.eq(Cell{
		value: dyn(-2)
	}.value, pyrt.box(true)) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if pyrt.eq(Cell{
		value: dyn(-2)
	}.value, pyrt.box(1.0)) {
		'True'
	} else {
		'False'
	}).str())
	println(if !pyrt.eq(Cell{
		value: dyn(2)
	}.value, pyrt.box(5)) {
		'True'
	} else {
		'False'
	})
}
