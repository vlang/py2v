module main

import pyrt

const codes = {
	'a': 1
}

pub struct Box {
pub mut:
	m map[int]string
}

fn (mut self Box) init() {
	self.m = map[int]string{
		1: 'one'
	}
}

fn (self Box) show(n int) {
	mut py2v_err_15 := ?IError(none)
	py2v_try_15: for {
		println(py2v_map_get_checked1[int, string](self.m, n) or {
			py2v_err_15 = err
			break py2v_try_15
		})
		break
	}
	if py2v_raised_15 := py2v_err_15 {
		if e := pyrt.caught(py2v_raised_15, 'KeyError') {
			println('field ${e}')
		} else {
			pyrt.fail(py2v_raised_15)
		}
	}
}

pub fn py2v_new_box() Box {
	mut py2v_instance := Box{}
	py2v_instance.init()
	return py2v_instance
}

fn peek_py(x map[string]int) !int {
	return py2v_map_get_checked1[string, int](x, 'zz')!
}

fn guarded(x map[string]int, key string) int {
	mut py2v_err_13 := ?IError(none)
	py2v_try_13: for {
		return py2v_map_get_checked1[string, int](x, key) or {
			py2v_err_13 = err
			break py2v_try_13
		}
	}
	if py2v_raised_13 := py2v_err_13 {
		if pyrt.caught(py2v_raised_13, 'KeyError') != none {
			return -1
		} else {
			pyrt.fail(py2v_raised_13)
		}
	} else {
		pyrt.unreachable()
	}
}

fn twice(x int) int {
	return py2v_integer_mul1(x, 2, 'keyerror_read.py:13', 'multiplication')
}

fn code(key string) int {
	mut found := 0
	mut py2v_err_14 := ?IError(none)
	py2v_try_14: for {
		found = py2v_map_get_checked1[string, int](codes, key) or {
			py2v_err_14 = err
			break py2v_try_14
		}
		break
	}
	if py2v_raised_14 := py2v_err_14 {
		if pyrt.caught(py2v_raised_14, 'KeyError') != none {
			found = -1
		} else {
			pyrt.fail(py2v_raised_14)
		}
	}
	return found
}

fn constant_py() !int {
	return py2v_map_get_checked1[string, int](codes, 'q')!
}

fn py2v_map_get_checked1[K, V](m map[K]V, key K) !V {
	return m[key] or { return pyrt.key_error(pyrt.box(key)) }
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
}

fn py2v_map_key_checked1[K, V](m map[K]V, key K) !K {
	if key !in m { return pyrt.key_error(pyrt.box(key)) }
	return key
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

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn main() {
	d := map[string]int{
		'a': 1
	}
	mut py2v_err_12 := ?IError(none)
	py2v_try_12: for {
		println(py2v_map_get_checked1[string, int](d, 'zz') or {
			py2v_err_12 = err
			break py2v_try_12
		})
		break
	}
	if py2v_raised_12 := py2v_err_12 {
		if e := pyrt.caught(py2v_raised_12, 'KeyError') {
			println('KeyError ${e}')
		} else {
			pyrt.fail(py2v_raised_12)
		}
	}
	lists := {
		'a': [1]
	}
	mut py2v_err_11 := ?IError(none)
	py2v_try_11: for {
		println(lists[py2v_map_key_checked1(lists, 'q') or {
			py2v_err_11 = err
			break py2v_try_11
		}])
		break
	}
	if py2v_raised_11 := py2v_err_11 {
		if pyrt.caught(py2v_raised_11, 'KeyError') != none {
			println('list value')
		} else {
			pyrt.fail(py2v_raised_11)
		}
	}
	box := py2v_new_box()
	mut py2v_err_10 := ?IError(none)
	py2v_try_10: for {
		println(py2v_map_get_checked1[int, string](box.m, 5) or {
			py2v_err_10 = err
			break py2v_try_10
		})
		break
	}
	if py2v_raised_10 := py2v_err_10 {
		if e := pyrt.caught(py2v_raised_10, 'KeyError') {
			println('int key ${e}')
		} else {
			pyrt.fail(py2v_raised_10)
		}
	}
	box.show(1)
	box.show(2)
	mut py2v_err_9 := ?IError(none)
	py2v_try_9: for {
		println(peek_py(d) or {
			py2v_err_9 = err
			break py2v_try_9
		})
		break
	}
	if py2v_raised_9 := py2v_err_9 {
		if e := pyrt.caught(py2v_raised_9, 'KeyError') {
			println('from function ${e}')
		} else {
			pyrt.fail(py2v_raised_9)
		}
	}
	mut py2v_err_8 := ?IError(none)
	py2v_try_8: for {
		println(twice(py2v_map_get_checked1[string, int](d, "it's") or {
			py2v_err_8 = err
			break py2v_try_8
		}) + 1)
		break
	}
	if py2v_raised_8 := py2v_err_8 {
		if e := pyrt.caught(py2v_raised_8, 'LookupError') {
			println('argument ${e}')
		} else {
			pyrt.fail(py2v_raised_8)
		}
	}
	nested := map[string]map[string]int{
		'a': {
			'b': 2
		}
	}
	mut py2v_err_7 := ?IError(none)
	py2v_try_7: for {
		println(py2v_map_get_checked1[string, int](nested[py2v_map_key_checked1(nested, 'a') or {
			py2v_err_7 = err
			break py2v_try_7
		}], 'c') or {
			py2v_err_7 = err
			break py2v_try_7
		})
		break
	}
	if py2v_raised_7 := py2v_err_7 {
		if e := pyrt.caught(py2v_raised_7, 'KeyError') {
			println('inner ${e}')
		} else {
			pyrt.fail(py2v_raised_7)
		}
	}
	mut py2v_err_6 := ?IError(none)
	py2v_try_6: for {
		println(py2v_map_get_checked1[string, int](nested[py2v_map_key_checked1(nested, 'x') or {
			py2v_err_6 = err
			break py2v_try_6
		}], 'b') or {
			py2v_err_6 = err
			break py2v_try_6
		})
		break
	}
	if py2v_raised_6 := py2v_err_6 {
		if e := pyrt.caught(py2v_raised_6, 'Exception') {
			println('outer ${e}')
		} else {
			pyrt.fail(py2v_raised_6)
		}
	}
	mut py2v_err_5 := ?IError(none)
	py2v_try_5: for {
		_ = py2v_map_get_checked1[string, int](nested[py2v_map_key_checked1(nested, 'a') or {
			py2v_err_5 = err
			break py2v_try_5
		}], 'q') or {
			py2v_err_5 = err
			break py2v_try_5
		}
		println('unreachable')
		break
	}
	if py2v_raised_5 := py2v_err_5 {
		if pyrt.caught(py2v_raised_5, 'KeyError') != none {
			println('bare read')
		} else {
			pyrt.fail(py2v_raised_5)
		}
	}
	mut py2v_err_4 := ?IError(none)
	py2v_try_4: for {
		println('value=${py2v_map_get_checked1[string, int](d, 'n') or {
			py2v_err_4 = err
			break py2v_try_4
		}}')
		break
	}
	if py2v_raised_4 := py2v_err_4 {
		if e := pyrt.caught(py2v_raised_4, 'ValueError', 'KeyError') {
			println('f-string ${e}')
		} else {
			pyrt.fail(py2v_raised_4)
		}
	}
	mut words := ['a', 'b']
	mut py2v_err_3 := ?IError(none)
	py2v_try_3: for {
		println(py2v_map_get_checked1[string, int](d, (py2v_list_pop_checked1[string](mut words, -1) or {
			py2v_err_3 = pyrt.raise('IndexError', err.msg())
			break py2v_try_3
		})) or {
			py2v_err_3 = err
			break py2v_try_3
		})
		break
	}
	if py2v_raised_3 := py2v_err_3 {
		if e := pyrt.caught(py2v_raised_3, 'KeyError') {
			println('call key ${e} ${words}')
		} else {
			pyrt.fail(py2v_raised_3)
		}
	}
	negative := {
		-1: 'end'
	}
	println(py2v_map_get1[int, string](negative, -1))
	mut py2v_err_2 := ?IError(none)
	py2v_try_2: for {
		println(py2v_map_get_checked1[int, string](negative, -2) or {
			py2v_err_2 = err
			break py2v_try_2
		})
		break
	}
	if py2v_raised_2 := py2v_err_2 {
		if e := pyrt.caught(py2v_raised_2, 'KeyError') {
			println('negative ${e}')
		} else {
			pyrt.fail(py2v_raised_2)
		}
	}
	println([(guarded(d, 'a')).str(), (guarded(d, 'b')).str(),
		(twice(py2v_map_get1[string, int](d, 'a'))).str(),
		(py2v_map_get1[string, int](nested[py2v_map_key1(nested, 'a')], 'b')).str()].join(' '))
	println((code('a')).str() + ' ' + (code('b')).str())
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		constant_py() or {
			py2v_err_1 = err
			break py2v_try_1
		}
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if e := pyrt.caught(py2v_raised_1, 'KeyError') {
			println('constant ${e}')
		} else {
			pyrt.fail(py2v_raised_1)
		}
	}
}
