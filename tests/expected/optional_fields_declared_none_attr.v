module main

pub struct Node {
pub mut:
	val  int
	next ?&Node
}

fn (mut self Node) init(val int) {
	self.val = val
	self.next = none
}

pub fn py2v_new_node(val int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(val)
	return py2v_instance
}

fn second(head &Node) int {
	return py2v_some1(head.next, 'val').val
}

fn py2v_some1[T](value ?&T, attr string) &T {
	return value or {
		flush_stdout()
		eprintln("AttributeError: 'NoneType' object has no attribute '${attr}'")
		exit(1)
	}
}

fn main() {
	mut first := py2v_new_node(1)
	first.next = py2v_new_node(2)
	total := second(first)
	second(py2v_new_node(total))
}
