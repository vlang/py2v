module main

import pyrt

type Any = pyrt.Value

pub struct C_struct {
pub mut:
	x Any
}

fn (mut self C_struct) init() {
	self.x = pyrt.box([pyrt.none_])
}

fn (self C_struct) put() {
	pyrt.set_index(self.x, pyrt.box(0), pyrt.box('abc'))
}

pub fn py2v_new_c_struct() C_struct {
	mut py2v_instance := C_struct{}
	py2v_instance.init()
	return py2v_instance
}

fn main() {
	c := py2v_new_c_struct()
	c.put()
	println(pyrt.str(pyrt.box([pyrt.item_at(c.x, pyrt.box(0))])))
	println(pyrt.str(pyrt.tuple_of(pyrt.box(pyrt.item_at(c.x, pyrt.box(0))))))
	println('${pyrt.str(pyrt.box([pyrt.item_at(c.x, pyrt.box(0)), pyrt.box(1)]))} ${pyrt.str(pyrt.tuple_of(pyrt.box(1), pyrt.box(pyrt.item_at(c.x, pyrt.box(0)))))}')
}
