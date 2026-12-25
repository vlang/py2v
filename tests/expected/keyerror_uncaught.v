module main

import pyrt

fn peek(x map[string]int) int {
	return py2v_map_get1[string, int](x, 'zz')
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn main() {
	d := map[string]int{
		'a': 1
	}
	println(peek(d))
}
