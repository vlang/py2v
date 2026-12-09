module main

fn main() {
	println(py2v_unsupported_string_reversed('this use of reversed(str) needs Python object semantics'))
	println(py2v_unsupported_string_enumerate('this use of enumerate(str) needs Python object semantics'))
	println(py2v_unsupported_string_set('this use of set(str) needs Python object semantics'))
}
