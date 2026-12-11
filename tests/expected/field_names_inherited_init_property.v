module main

pub struct A_struct {
pub mut:
	value int
}

fn (mut self A_struct) init() {
	self.value = self.val()
}

fn (self A_struct) val() int {
	return 1
}

pub fn py2v_new_a_struct() A_struct {
	mut py2v_instance := A_struct{}
	py2v_instance.init()
	return py2v_instance
}

pub struct B_struct {
	A_struct
}

fn (self B_struct) val() int {
	return 2
}

fn main() {
	println(py2v_unsupported_init_b_inherited_override_dispatch_1().value)
}
