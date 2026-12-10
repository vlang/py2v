module main

fn span(n int) ?[2]int {
	return if n != 0 { [n, n + 1] } else { none }
}

fn show(pair ?[2]int, run ?[]int) {
	if pair != none {
		println((py2v_optional_int_tuple_text1(pair)).str() + ' ' + ('<${py2v_optional_int_tuple_text1(pair)}>').str() + ' ' + (py2v_optional_int_tuple_text1(pair)).str())
	}
	if run != none {
		println((py2v_optional_int_tuple_text1(run)).str() + ' ' + ('<${py2v_optional_int_tuple_text1(run)}>').str() + ' ' + (py2v_optional_int_tuple_text1(run)).str())
	} else {
		println('no run')
	}
	println((py2v_optional_int_tuple_text1(pair)).str() + ' ' + (py2v_optional_int_tuple_text1(run)).str() + ' ' + ('[${py2v_optional_int_tuple_text1(pair)}] [${py2v_optional_int_tuple_text1(run)}]').str() + ' ' + ('${py2v_optional_int_tuple_text1(run)}').str() + ' ' + ('${py2v_optional_int_tuple_text1(pair)}').str())
	println('${py2v_optional_int_tuple_text1(pair)} ${py2v_optional_int_tuple_text1(run)}')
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
		return if v := value { py2v_int_tuple_text1(v) } else { 'None' }
	} $else {
		return py2v_int_tuple_text1(value)
	}
}

fn py2v_optional_repr1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_repr1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_repr1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else {
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn main() {
	show([1, -2], [3, 4, 5])
	show([0, 0], [7])
	show(none, none)
	println((py2v_optional_int_tuple_text1(span(1))).str() + ' ' + (py2v_optional_int_tuple_text1(span(0))).str() + ' ' + ('${py2v_optional_int_tuple_text1(span(2))}').str() + ' ' + ('${py2v_optional_int_tuple_text1(span(3))}').str() + ' ' + ('${py2v_optional_int_tuple_text1(span(4))}').str())
	println('${py2v_optional_int_tuple_text1(span(1))} ${py2v_optional_int_tuple_text1(span(0))} ${py2v_optional_int_tuple_text1(span(2))}')
	println(('(' + [py2v_optional_int_tuple_text1(span(1)), py2v_optional_repr1(2)].join(', ') + ')').str() + ' ' + ('(' + [
		py2v_optional_int_tuple_text1(span(0)),
		py2v_optional_repr1(3),
	].join(', ') + ')').str())
}
