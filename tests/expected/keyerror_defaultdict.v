module main

import datatypes
import pyrt

fn lookup(table map[string]int, key string) int {
	return table[key]
}

fn py2v_map_get_checked1[K, V](m map[K]V, key K) !V {
	return m[key] or { return pyrt.key_error(pyrt.box(key)) }
}

fn main() {
	missing := map[string]int{}
	tally := (fn (items []string) map[string]int {
		mut m := map[string]int{}
		for item in items { m[item]++ }
		return m
	})(['a', 'b', 'a'])
	println((missing['zz']).str() + ' ' + (tally['zz']).str() + ' ' + (tally['a']).str())
	println([(lookup(missing, 'yy')).str(), (lookup(tally, 'xx')).str()].join(' '))
	plain := {
		'a': 1
	}
	mut py2v_err_1 := ?IError(none)
	py2v_try_1: for {
		println(py2v_map_get_checked1[string, int](plain, 'zz') or {
			py2v_err_1 = err
			break py2v_try_1
		})
		break
	}
	if py2v_raised_1 := py2v_err_1 {
		if e := pyrt.caught(py2v_raised_1, 'KeyError') {
			println('plain ${e}')
		} else {
			pyrt.fail(py2v_raised_1)
		}
	}
}
