module main

import pyrt

type Any = pyrt.Value

pub struct Node {
pub mut:
	value          int
	next           Any
	prev           Any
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
	self.prev = none
}

fn main() {
	// del first.next  // unsupported: attribute deletion
	mut first := py2v_unsupported_init_node_unknown_field_type_next_prev_1()
	mut second := py2v_unsupported_init_node_unknown_field_type_next_prev_2()
	first.next, second.prev = second, first
	println('${first.next.value} ${second.prev.value}')
	println(if (typeof(first.next).name != '') { 'True' } else { 'False' })
}
