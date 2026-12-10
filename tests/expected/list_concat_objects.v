module main

pub struct C_struct {
pub mut:
	x int
}

fn (mut self C_struct) init(x int) {
	self.x = x
}

pub fn py2v_new_c_struct(x int) C_struct {
	mut py2v_instance := C_struct{}
	py2v_instance.init(x)
	return py2v_instance
}

fn main() {
	mut a := [py2v_new_c_struct(2)]
	b := a + [py2v_new_c_struct(3)]
	a[0].x = 9
	println(b[0].x)
}
