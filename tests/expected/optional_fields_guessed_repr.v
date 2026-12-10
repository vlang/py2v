module main

import pyrt

type Any = pyrt.Value

pub struct Node {
pub mut:
	value          int
	next           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Node) py2v_equal1(b Node) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Node) == (b Node) bool {
	return a.py2v_equal1(b)
}

fn (mut self Node) init(value int) {
	self.value = value
	self.next = none
}

fn (self Node) py2v_dunder_repr() string {
	return 'Node(${self.value}, ${self.next})'
}

fn main() {
	mut first := py2v_unsupported_init_node_unknown_field_type_next_1()
	first.next = py2v_unsupported_init_node_unknown_field_type_next_2()
	println('${first} ${first.next.value}')
}
