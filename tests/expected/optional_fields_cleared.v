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

fn drop(mut node &Node) {
	node.next = none
}

fn after(head &Node, mut other &Node) int {
	if !py2v_absent1(head.next) {
		drop(mut other)
		return py2v_some1(head.next, 'val').val
	}
	return -1
}

fn py2v_absent1[T](value ?&T) bool {
	return value == none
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
	mut other := py2v_new_node(3)
	println(after(first, mut other))
	mut alias := first
	if !py2v_absent1(first.next) {
		println(py2v_some1(first.next, 'val').val)
	}
	println(after(first, mut alias))
}
