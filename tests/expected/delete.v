module main

import pyrt

fn show() {
	my_list := [1, 2, 3, 4, 5]
	my_list.delete(2)
	println(my_list.len)
	my_dict := {
		'a': 1
		'b': 2
		'c': 3
	}
	my_dict.delete(py2v_map_key1(my_dict, 'b'))
	println(my_dict.len)
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn main() {
	show()
}
