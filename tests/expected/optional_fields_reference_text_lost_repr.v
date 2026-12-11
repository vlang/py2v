module main

pub struct Node {
pub mut:
	value string
	next  ?&Node
}

fn (mut self Node) init(value string) {
	self.value = value
	self.next = none
}

fn (self &Node) py2v_dunder_repr() string {
	return 'N(${self.value})'
}

fn (self Node) str() string {
	panic('py2v_unsupported_class_repr_conversion: __repr__ formats a value without the conversion or format spec it asks for')
}

pub fn py2v_new_node(value string) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(value)
	return py2v_instance
}

fn main() {
	a := py2v_new_node('hello')
	println(py2v_unsupported_class_repr_conversion('__repr__ loses a requested conversion or format in a sequence'))
	println(py2v_unsupported_class_repr_conversion('__repr__ loses a requested conversion or format in a sequence'))
	nodes := [a]
	println(py2v_unsupported_class_repr_conversion('__repr__ loses a requested conversion or format in a list'))
}
