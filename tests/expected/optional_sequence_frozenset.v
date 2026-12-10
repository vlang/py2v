module main

import pyrt

type Any = pyrt.Value

fn pair(n int) ?Any {
	return if n != 0 {
		(pyrt.frozenset_from(pyrt.box(pyrt.box([pyrt.box(2), pyrt.box(3)]))) or { pyrt.fail(err) })
	} else {
		pyrt.none_
	}
}

fn main() {
	println((py2v_unsupported_optional_sequence_text('V shows a set, a tuple or bytes that may be None as a list')).str() + ' ' + (py2v_unsupported_optional_sequence_text('V shows a set, a tuple or bytes that may be None as a list')).str())
}
