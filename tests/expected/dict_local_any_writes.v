module main

import pyrt

type Any = pyrt.Value

fn main_func() {
	mut values := map[string]Any{
		'item': pyrt.box('first')
	}
	println(pyrt.str(values[py2v_map_key1(values, 'item')]))
	values['item'] = 2
	println(pyrt.str(values[py2v_map_key1(values, 'item')]))
	values['other'] = 'last'
	println((pyrt.str(values[py2v_map_key1(values, 'other')])).str() + ' ' + (values.len).str())
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn main() {
	main_func()
}
