module main

import pyrt

type Any = pyrt.Value

// NOTE: Tuple[string, int] — define a struct with named fields
fn pair(label string, n int) []Any {
	println(label)
	return [label, n]
}

fn py2v_runtime_tuple_text1[T](values []T) string {
	mut items := []string{cap: values.len}
	for item in values {
		items << pyrt.repr(pyrt.box(item))
	}
	trailing := if items.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
}

fn main() {
	println('[' + [pair('one', 1), pair('two', 2)].map(py2v_runtime_tuple_text1(it)).join(', ') + ']')
	println('[' + [pair("it's", 3)].map(py2v_runtime_tuple_text1(it)).join(', ') + ']')
}
