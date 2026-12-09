module main

import pyrt

fn show(value string) {
	println(py2v_tuple_text1(value.runes().map(it.str())))
	println(py2v_tuple_text1(value.runes().map(it.str())))
}

fn py2v_tuple_text1[T](values []T) string {
	mut items := []pyrt.Value{cap: values.len}
	for value in values {
		items << pyrt.box(value)
	}
	return pyrt.str(pyrt.tuple_of(...items))
}

fn main() {
	println("('0', '1', '2', '3')")
	println('()')
	println('(\"\'\",)')
	println("('e', '́', '🙂')")
	show('é')
	show('é🙂')
}
