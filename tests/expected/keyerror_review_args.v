module main

import pyrt

fn py2v_map_get_checked1[K, V](m map[K]V, key K) !V {
	return m[key] or { return pyrt.key_error(pyrt.box(key)) }
}

fn main() {
	d := map[bool]int{
		true: 1
	}
	mut py2v_err_3 := ?IError(none)
	py2v_try_3: for {
		println(py2v_map_get_checked1[bool, int](d, false) or {
			py2v_err_3 = err
			break py2v_try_3
		})
		break
	}
	if py2v_raised_3 := py2v_err_3 {
		if e := pyrt.caught(py2v_raised_3, 'KeyError') {
			println('${e.str()} ${pyrt.repr(pyrt.Value(pyrt.new_tuple(e.args)))}')
		} else {
			pyrt.fail(py2v_raised_3)
		}
	}
	s := map[string]int{
		'a': 1
	}
	mut py2v_err_2 := ?IError(none)
	py2v_try_2: for {
		println(py2v_map_get_checked1[string, int](s, "it's") or {
			py2v_err_2 = err
			break py2v_try_2
		})
		break
	}
	if py2v_raised_2 := py2v_err_2 {
		if e := pyrt.caught(py2v_raised_2, 'LookupError') {
			println(pyrt.repr(pyrt.Value(pyrt.new_tuple(e.args))))
		} else {
			pyrt.fail(py2v_raised_2)
		}
	}
	n := map[int]int{
		1: 2
	}
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		println(py2v_map_get_checked1[int, int](n, -5) or {
			py2v_err_1 = err
			break py2v_try_1
		})
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if e := pyrt.caught(py2v_raised_1, 'Exception') {
			println('${e.str()} ${pyrt.repr(pyrt.Value(pyrt.new_tuple(e.args)))}')
		} else {
			pyrt.fail(py2v_raised_1)
		}
	}
}
