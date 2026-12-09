module main

import pyrt

fn py2v_map_get_checked1[K, V](m map[K]V, key K) !V {
	return m[key] or { return pyrt.key_error(pyrt.box(key)) }
}

fn main() {
	d := map[string]int{
		'a': 1
	}
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		println(py2v_map_get_checked1[string, int](d, 'b') or {
			py2v_err_1 = err
			break py2v_try_1
		})
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if e := pyrt.caught(py2v_raised_1, 'KeyError') {
			println(py2v_unsupported_keyerror_args('caught KeyError.args requires Python tuple semantics')[0])
		} else {
			pyrt.fail(py2v_raised_1)
		}
	}
}
