module main

fn text(py2v_value_in1 ?string) {
	mut value := py2v_value_in1
	if value == none {
		value = 'fallback'
	}
	if value != none {
		println(py2v_optional_text1(value))
	}
}

fn flag(py2v_value_in2 ?bool) {
	mut value := py2v_value_in2
	if value == none {
		value = true
	}
	if value != none {
		if value {
			println('enabled')
		}
	}
}

fn overwrite(py2v_value_in3 ?string) {
	mut value := py2v_value_in3
	value = 'changed'
	if value != none {
		println(py2v_optional_text1(value))
	}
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
	text(none)
	text('given')
	flag(none)
	mut caller := 'original'
	overwrite(caller)
	println(caller)
	mut caller_none := ?string(none)
	overwrite(caller_none)
	if caller_none == none {
		println('caller-none')
	}
}
