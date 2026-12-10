module main

fn show(pair ?[2]int, run ?[]int) {
	if pair != none {
		println((py2v_optional_int_tuple_text1(pair)).str() + ' ' + ('<${py2v_optional_int_tuple_text1(pair)}>').str() + ' ' + (py2v_optional_int_tuple_text1(pair)).str())
	}
	if run != none {
		println((py2v_optional_int_tuple_text1(run)).str() + ' ' + ('<${py2v_optional_int_tuple_text1(run)}>').str() + ' ' + (py2v_optional_int_tuple_text1(run)).str())
	} else {
		println('no run')
	}
}

fn py2v_int_tuple_text1[T](values T) string {
	mut items := []string{cap: values.len}
	for value in values {
		items << value.str()
	}
	trailing := if values.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
}

fn py2v_optional_int_tuple_text1[T](value T) string {
	$if T is $option {
		$compile_error('py2v_unsupported_optional_sequence_text: V shows a set, a tuple or bytes that may be None as a list')
	} $else {
		return py2v_int_tuple_text1(value)
	}
}

fn main() {
	show([1, -2], [3, 4, 5])
	show([0, 0], [7])
	show(none, none)
}
