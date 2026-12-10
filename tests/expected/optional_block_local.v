module main

import pyrt

fn promotion(use_piece bool, symbol string) ?int {
	mut selected := ?int(none)
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		selected = if use_piece {
			py2v_typed_list_index1(['n', 'b'], symbol) or {
				py2v_err_1 = err
				break py2v_try_1
			}
		} else {
			none
		}
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if pyrt.caught(py2v_raised_1, 'ValueError') != none {
			return none
		} else {
			pyrt.fail(py2v_raised_1)
		}
	}
	return selected
}

fn py2v_typed_list_index1[T](items []T, needle T) !int {
	index := items.index(needle)
	if index < 0 {
		return pyrt.raise('ValueError', pyrt.repr(pyrt.box(needle)) + ' is not in list')
	}
	return index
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
	chosen := promotion(true, 'b')
	if chosen != none {
		println(py2v_optional_text1(chosen))
	}
	println(if promotion(false, 'b') == none { 'True' } else { 'False' })
	println(if promotion(true, 'x') == none { 'True' } else { 'False' })
}
