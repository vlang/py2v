module main

pub struct P_struct {
pub mut:
	s string
}

fn (mut self P_struct) init(s string) {
	self.s = s
}

fn (self P_struct) py2v_dunder_repr() string {
	return 'P(${self.s})'
}

fn (self P_struct) str() string {
	panic('py2v_unsupported_class_repr_conversion: __repr__ formats a value without the conversion or format spec it asks for')
}

pub fn py2v_new_p_struct(s string) P_struct {
	mut py2v_instance := P_struct{}
	py2v_instance.init(s)
	return py2v_instance
}

fn main() {
	println(py2v_new_p_struct("a'b"))
}
