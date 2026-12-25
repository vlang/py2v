module main

import pyrt

type Any = pyrt.Value

fn main_func() {
	mut values := map[string]Any{
		'item': pyrt.box('first')
	}
	println(pyrt.str(py2v_map_get1[string, Any](values, 'item')))
	values['item'] = 2
	println(pyrt.str(py2v_map_get1[string, Any](values, 'item')))
	values['other'] = 'last'
	println((pyrt.str(py2v_map_get1[string, Any](values, 'other'))).str() + ' ' + (values.len).str())
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn main() {
	main_func()
}
