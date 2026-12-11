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

pub struct Queue {
pub mut:
	head           Any
	tail           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Queue) py2v_equal1(b Queue) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Queue) == (b Queue) bool {
	return a.py2v_equal1(b)
}

fn (mut self Queue) init() {
	self.head = none
	self.tail = none
}

fn (mut self Queue) put(value int) {
	node := py2v_unsupported_init_node_unknown_field_type_next_1()
	if self.tail == none {
		self.head = node
	} else {
		self.tail.next = node
	}
	self.tail = node
}

fn (mut self Queue) get() int {
	node := self.head
	self.head = node.next
	if self.head == none {
		self.tail = none
	}
	return node.value
}

fn main() {
	mut queue := py2v_unsupported_init_queue_unknown_field_type_head_tail_2()
	mut other := queue
	other.put(1)
	queue.put(2)
	println((queue.get()).str() + ' ' + (other.get()).str() + ' ' + (if queue.head == none {
		'True'
	} else {
		'False'
	}).str())
}
