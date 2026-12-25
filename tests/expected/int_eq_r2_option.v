module main

import pyrt

type Any = pyrt.Value

fn misses(d map[string]Any, keys []string, seed bool) int {
	mut n := 0
	for k in keys {
		mut v_ := ?Any(none)
		if seed {
			v_ = 5
		}
		if (k in d) {
			v_ = py2v_map_get1[string, Any](d, k)
		}
		if v_ == none {
			n = py2v_integer_add1(n, 1, 'int_eq_r2_option.py:12', 'addition')
		}
	}
	return n
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn main() {
	println(misses(map[string]Any{
		'a': pyrt.box(1)
		'b': pyrt.box('x')
	}, ['a', 'c', 'b', 'd'], false))
}
