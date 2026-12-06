module main

import pyrt

// TODO(py2v): 1 except handler(s) need a V Result equivalent:
//   except ValueError (1 stmt)

type Any = pyrt.Value

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn main() {
	mut values := [pyrt.box(dyn(2)), pyrt.box('a'), pyrt.box('b')]
	values.delete(values.index('a'))
	// except handlers are not translated: see the TODO(py2v) note above
	//   except ValueError: 1 statement(s) need an `or { ... }` equivalent
	println(values.len)
}
