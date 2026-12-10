module main

import os

pub struct Node {
pub mut:
	n    int
	next ?&Node
}

fn (mut self Node) init(n int) {
	self.n = n
	self.next = none
}

pub fn py2v_new_node(n int) &Node {
	mut py2v_instance := &Node{}
	py2v_instance.init(n)
	return py2v_instance
}

fn main() {
	mut a := py2v_new_node(1)
	a.next = py2v_new_node(2)
	mut alias := a
	if a.next != none {
		println(a.next.n)
		defer {
			alias.next = none
		}
		println('try')
	}
	println(('done').str() + ' ' + (if a.next == none { 'True' } else { 'False' }).str())
	mut b := py2v_new_node(1)
	b.next = py2v_new_node(3)
	mut other := b
	if b.next != none {
		println(b.next.n)
		{
			mut f := os.open('/dev/null') or { panic(err) }
			defer { f.close() }
			other.next = none
		}
	}
	println(('done').str() + ' ' + (if b.next == none { 'True' } else { 'False' }).str())
}
