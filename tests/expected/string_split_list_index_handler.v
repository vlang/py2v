module main

import pyrt

fn find_key_py(text string, sep string, key string) !int {
	return py2v_dynamic_list_index1((py2v_string_split1(text, sep, -1, false) or { return pyrt.raise('ValueError', err.msg()) }), key)!
}

fn py2v_dynamic_list_index1[T, U](items T, needle U) !int {
	return pyrt.to_int(pyrt.call_method(pyrt.box(items), 'index', [pyrt.box(needle)])!)
}

fn py2v_string_split1(text string, sep string, limit i64, from_right bool) ![]string {
	if sep == '' {
		return error('empty separator')
	}
	n := if limit < 0 || limit >= i64(text.len) { 0 } else { int(limit) + 1 }
	return if from_right { text.rsplit_nth(sep, n).reverse() } else { text.split_nth(sep, n) }
}

fn main() {
	py2v_seq1 := [[',', 'b'], [',', 'z'], ['', 'a']]
	for py2v_item2 in py2v_seq1 {
		sep := py2v_item2[0]
		key := py2v_item2[1]
		mut py2v_err_1 := ?IError(none)
		py2v_try_1: for {
			println(find_key_py('a,b', sep, key) or {
				py2v_err_1 = err
				break py2v_try_1
			})
			break
		}
		if py2v_raised_1 := py2v_err_1 {
			if pyrt.caught(py2v_raised_1, 'ValueError') != none {
				println('ValueError for key ${key}')
			} else {
				pyrt.fail(py2v_raised_1)
			}
		}
	}
}
