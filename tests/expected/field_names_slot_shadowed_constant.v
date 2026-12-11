module main

import pyrt

// TODO(py2v): 1 except handler(s) need a V Result equivalent:
//   except AttributeError (1 stmt)

type Any = pyrt.Value

const a_limit = 3

pub struct A_struct {
}

fn (self A_struct) f() int {
	return py2v_unsupported_slot_shadowed_class_constant('a subclass slot can override an inherited class constant')
}

pub struct B_struct {
	A_struct
pub mut:
	limit Any
}

fn main() {
	println(B_struct{}.f())
	// except handlers are not translated: see the TODO(py2v) note above
	//   except AttributeError: 1 statement(s) need an `or { ... }` equivalent
}
