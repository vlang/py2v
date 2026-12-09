module main

import pyrt

type Any = pyrt.Value

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn main() {
	mut d := map[string]Any{
		'a': pyrt.box(1)
	}
	println(pyrt.str(d[py2v_map_key1(d, 'a')]))
	d['b'] = 'hi'
	println((pyrt.str(d[py2v_map_key1(d, 'a')])).str() + ' ' + (pyrt.str(d[py2v_map_key1(d, 'b')])).str())
	d['a'] = 7
	println(pyrt.str(pyrt.box(d)))
}
