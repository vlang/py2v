module main

import pyrt

type Any = pyrt.Value

pub struct Box {
pub mut:
	val            int
	tag            Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Box) py2v_equal1(b Box) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Box) == (b Box) bool {
	return a.py2v_equal1(b)
}

fn (mut self Box) init(val int, tag Any) {
	self.val = val
	self.tag = tag
}

pub fn py2v_new_box(val int, tag Any) Box {
	mut py2v_instance := Box{}
	py2v_instance.init(val, tag)
	return py2v_instance
}

fn main() {
	a := py2v_new_box(1, 2)
	b := py2v_new_box(1, 2)
	println((if a.py2v_equal1(a) { 'True' } else { 'False' }).str() + ' ' + (if a.py2v_equal1(b) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if !a.py2v_equal1(b) { 'True' } else { 'False' }).str() + ' ' + (if !b.py2v_equal1(b) {
		'True'
	} else {
		'False'
	}).str())
	c := a
	println((if c.py2v_equal1(a) { 'True' } else { 'False' }).str() + ' ' + (if !a.py2v_equal1(c) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if c.py2v_equal1(a) { 'same' } else { 'other' }).str())
}
