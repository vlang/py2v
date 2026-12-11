module main

pub struct Bag {
pub mut:
	n int
}

fn (mut self Bag) init() {
	self.n = 2
}

fn (self Bag) len() int {
	return self.n
}

pub fn py2v_new_bag() Bag {
	mut py2v_instance := Bag{}
	py2v_instance.init()
	return py2v_instance
}

fn len(b Bag) int {
	return 7
}

fn main() {
	println(len(py2v_new_bag()))
}
