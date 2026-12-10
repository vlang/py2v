module main

import pyrt

type Any = pyrt.Value

pub struct B_struct {
}

fn (self B_struct) init_subclass____(cls Any) {
	println('SIDE')
}

pub struct C_struct {
	B_struct
}

fn f() int {
	return a
}

fn main() {
	z := 2
	a := z + 3
	println(f())
}
