module main

import pyrt

type Any = pyrt.Value

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn main() {
	mut d := map[string]Any{
		'a': pyrt.box(1)
	}
	println(pyrt.str(py2v_map_get1[string, Any](d, 'a')))
	d['b'] = 'hi'
	println((pyrt.str(py2v_map_get1[string, Any](d, 'a'))).str() + ' ' + (pyrt.str(py2v_map_get1[string, Any](d, 'b'))).str())
	d['a'] = 7
	println(pyrt.str(pyrt.box(d)))
}
