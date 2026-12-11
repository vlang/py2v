module main

pub struct A_struct {
}

fn (self A_struct) print_value() int {
	return self.value()
}

fn (self A_struct) value() int {
	return 1
}

pub struct B_struct {
	A_struct
}

fn (self B_struct) value() int {
	return 3
}

fn main() {
	println(py2v_unsupported_uppercase_virtual_override('inherited method uses embedded base rather than Python subclass dispatch').print_value())
}
