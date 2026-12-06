module main

import pyrt

type Any = pyrt.Value

pub struct Parent {
pub mut:
	value Any
}

pub fn (a Parent) py2v_equal1(b Parent) bool {
	return pyrt.eq(a.value, b.value)
}

pub fn (a Parent) == (b Parent) bool {
	return a.py2v_equal1(b)
}

pub struct Child {
	Parent
pub mut:
	label string
}

pub fn (a Child) py2v_equal1(b Child) bool {
	return pyrt.eq(a.value, b.value) && a.label == b.label
}

pub fn (a Child) == (b Child) bool {
	return a.py2v_equal1(b)
}

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn main() {
	left := Child{
		label:  'x'
		Parent: Parent{ value: dyn(2) }
	}
	println((if left == Child{
		label:  'x'
		Parent: Parent{ value: 5 }
	} {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if left == Child{
		label:  'y'
		Parent: Parent{ value: 5 }
	} {
		'True'
	} else {
		'False'
	}).str())
}
