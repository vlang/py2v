module main

import pyrt

type Any = pyrt.Value

pub struct CircularQueue {
pub mut:
	array          Any
	front          int
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a CircularQueue) py2v_equal1(b CircularQueue) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a CircularQueue) == (b CircularQueue) bool {
	return a.py2v_equal1(b)
}

fn (mut self CircularQueue) init(n int) {
	self.array = pyrt.box([pyrt.none_].repeat(n))
	self.front = 0
}

fn (self CircularQueue) put(data int) {
	pyrt.set_index(self.array, pyrt.box(self.front), pyrt.box(data))
}

fn (self CircularQueue) first() Any {
	return pyrt.item_at(self.array, pyrt.box(self.front))
}

pub fn py2v_new_circular_queue(n int) CircularQueue {
	mut py2v_instance := CircularQueue{}
	py2v_instance.init(n)
	return py2v_instance
}

fn main() {
	q := py2v_new_circular_queue(3)
	println(pyrt.str(q.first()))
	q.put(5)
	println(pyrt.str(q.first()))
	println(pyrt.str(q.array))
}
