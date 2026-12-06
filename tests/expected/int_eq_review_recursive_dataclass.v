module main

import pyrt

type Any = pyrt.Value

pub struct Node {
pub mut:
	value Any
	next  ?&Node = none
}

pub fn (a Node) py2v_equal1(b Node) bool {
	return pyrt.eq(a.value, b.value) && a.next == b.next
}

pub fn (a Node) == (b Node) bool {
	return a.py2v_equal1(b)
}

fn main() {
	println((if (&Node{
		value: 1
	}).py2v_equal1(*(&Node{
		value: 1
	})) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if (&Node{
		value: 1
	}).py2v_equal1(*(&Node{
		value: 2
	})) {
		'True'
	} else {
		'False'
	}).str())
}
