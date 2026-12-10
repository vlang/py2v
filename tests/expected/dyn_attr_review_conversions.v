module main

import pyrt

type Any = pyrt.Value

pub struct C_struct {
pub mut:
	x Any
}

fn (mut self C_struct) init() {
	self.x = pyrt.none_
}

fn (mut self C_struct) put() {
	self.x = "café 'q'"
}

pub fn py2v_new_c_struct() C_struct {
	mut py2v_instance := C_struct{}
	py2v_instance.init()
	return py2v_instance
}

fn main() {
	mut c := py2v_new_c_struct()
	c.put()
	println('${pyrt.repr(c.x)}')
	println('${pyrt.ascii(c.x)}')
	println('${pyrt.str(c.x)}|${pyrt.str(c.x)}')
}
