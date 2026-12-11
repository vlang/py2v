module main

pub struct A_struct {
pub mut:
	count int
}

fn (mut self A_struct) init() {
	self.count = 3
}

fn (self A_struct) get() int {
	return self.count
}

pub fn py2v_new_a_struct() A_struct {
	mut py2v_instance := A_struct{}
	py2v_instance.init()
	return py2v_instance
}

pub struct B_struct {
	A_struct
pub mut:
	count int
}

fn (mut self B_struct) init() {
	self.A_struct.init()
	self.count = 8
}

pub fn py2v_new_b_struct() B_struct {
	mut py2v_instance := B_struct{}
	py2v_instance.init()
	return py2v_instance
}

fn main() {
	println(py2v_new_b_struct().get())
}

const py2v_unsupported_inherited_renamed_field_guard1 = py2v_unsupported_inherited_renamed_field('field COUNT shadows an inherited field under V embedding')
