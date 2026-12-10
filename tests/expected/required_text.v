module main

fn find(path ?string) ?string {
	return path
}

fn describe(path string) string {
	return '[' + path + ']'
}

fn report(py2v_path_in1 ?string, fallback ?string) ?string {
	mut path := py2v_path_in1
	if !(path != none && path != '') {
		path = find(fallback)
		if path == none {
			return none
		}
	}
	return describe((path or { panic('unreachable None after string narrowing') }))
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
	result := report(none, 'found')
	if result != none {
		println(py2v_optional_text1(result))
	}
	println(if report(none, none) == none { 'True' } else { 'False' })
}
