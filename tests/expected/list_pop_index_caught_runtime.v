module main

import pyrt

fn position_py(values []string, target string) !int {
	return py2v_typed_list_index1(values, target)!
}

fn remove_at_py(mut values []string, index int) !string {
	return py2v_list_pop_checked1[string](mut values, index) or { return pyrt.raise('IndexError', err.msg()) }
}

fn try_remove_py(mut values []string, index int) !string {
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		return remove_at_py(mut values, index) or {
			py2v_err_1 = err
			break py2v_try_1
		}
	}
	if py2v_raised_1 := py2v_err_1 {
		if error := pyrt.caught(py2v_raised_1, 'LookupError') {
			return 'lookup: ' + error.str()
		} else {
			return py2v_raised_1
		}
	} else {
		pyrt.unreachable()
	}
}

fn py2v_typed_list_index1[T](items []T, needle T) !int {
	index := items.index(needle)
	if index < 0 {
		return pyrt.raise('ValueError', pyrt.repr(pyrt.box(needle)) + ' is not in list')
	}
	return index
}

fn py2v_list_pop_checked1[T](mut items []T, index int) !T {
	position := if index < 0 { items.len + index } else { index }
	if position < 0 || position >= items.len {
		message := if items.len == 0 { 'pop from empty list' } else { 'pop index out of range' }
		return error(message)
	}
	value := items[position]
	items.delete(position)
	return value
}

fn py2v_entry1() ! {
	mut words := ['a', 'b', 'c']
	println(position_py(words, 'b')!)
	println('${try_remove_py(mut words, 1)!} ${words}')
	println('${try_remove_py(mut words, 7)!} ${words}')
	println('${try_remove_py(mut words, -1)!} ${words}')
	println('${try_remove_py(mut words, 0)!} ${words}')
	println('${try_remove_py(mut words, 0)!} ${words}')
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
