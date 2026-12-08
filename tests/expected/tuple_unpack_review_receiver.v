module main

pub struct P_struct {
pub mut:
	k int
}

fn (mut self P_struct) init() {
	self.k = 3
}

fn (self P_struct) pair() (int, int) {
	return self.k, self.k + 1
}

pub fn py2v_new_p_struct() P_struct {
	mut py2v_instance := P_struct{}
	py2v_instance.init()
	return py2v_instance
}

fn main_func() {
	p := py2v_new_p_struct()
	a, b := p.pair()
	println('${a} ${b}')
}

fn main() {
	main_func()
}
