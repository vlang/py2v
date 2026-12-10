module main

fn show(ranks map[string]int, rank int, words []string) {
	mut name := ?string(none)
	for k, v_ in ranks {
		if v_ == rank {
			name = k
			break
		}
	}
	if name == none {
		println('no name')
	} else {
		println(py2v_optional_text1(name))
	}
	mut long_word := 'none'
	for w in words {
		if w.len_utf8() > 3 {
			long_word = w
			break
		}
	}
	println(long_word)
	mut py2v_first1 := 'nothing'
	for w in words {
		if w.starts_with('z') {
			py2v_first1 = w.to_upper()
			break
		}
	}
	println(py2v_first1)
	mut missing := ?string(none)
	for k, v_ in ranks {
		if v_ > 99 {
			missing = k
			break
		}
	}
	println(if missing == none { 'True' } else { 'False' })
}

fn py2v_optional_text1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_text1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_text1(*value)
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
		return value
	} $else {
		$for method in T.methods {
			$if method.name == 'str' {
				return value.str()
			}
		}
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
	show(map[string]int{
		'a': 1
		'b': 2
	}, 2, ['ab', 'abcd', 'zed'])
}
