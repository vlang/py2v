module main

pub struct Node {
pub mut:
	value int
	next  ?&Node
}

fn (mut self Node) init(value int) {
	self.value = value
	self.next = none
}

pub fn py2v_new_node(value int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(value)
	return py2v_instance
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
}

fn main() {
	mut cursor := none
	for step in int(0) .. int(3) {
		mut node := py2v_new_node(step)
		node.next = cursor
		cursor = node
	}
	println((py2v_some1(cursor, 'value').value).str() + ' ' + (py2v_some1(py2v_some1(cursor, 'next').next, 'value').value).str() + ' ' + (if py2v_some1(py2v_some1(py2v_some1(cursor, 'next').next, 'next').next, 'next').next == none {
		'True'
	} else {
		'False'
	}).str())
	cursor = none
	println(py2v_unsupported_optional_default_object_text('Python default object text requires an identity-based repr'))
}
