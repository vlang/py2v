module main

pub struct B_struct {
}

fn (self B_struct) py2v_dunder_repr() string {
	return 'base'
}

fn (self B_struct) str() string {
	return self.py2v_dunder_repr()
}

pub struct D_struct {
	B_struct
}

fn (self D_struct) str() string {
	return self.py2v_dunder_repr()
}

pub struct E_struct {
	B_struct
}

fn (self E_struct) py2v_dunder_repr() string {
	return 'e'
}

fn (self E_struct) str() string {
	return self.py2v_dunder_repr()
}

fn main() {
	println(D_struct{})
	println(E_struct{})
	println(B_struct{})
}
