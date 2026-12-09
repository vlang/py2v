module main

pub struct Box {
pub mut:
	a int
}

fn (mut self Box) init() {
	self.a = 0
}

pub fn py2v_new_box() Box {
	mut py2v_instance := Box{}
	py2v_instance.init()
	return py2v_instance
}

fn pair() (int, int) {
	return 3, 4
}

fn main_func() {
	mut obj := py2v_new_box()
	py2v_unpack_result1, py2v_unpack_result2 := pair()
	obj.a = py2v_unpack_result1
	b := py2v_unpack_result2
	println('${obj.a} ${b}')
}

fn main() {
	main_func()
}
