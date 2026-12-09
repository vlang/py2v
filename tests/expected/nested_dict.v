module main

import pyrt

fn nested_containers() bool {
	codes := {
		'KEY': [1, 3]
	}
	return 1 in codes[py2v_map_key1(codes, 'KEY')]
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn main() {
	if nested_containers() {
		println('OK')
	}
}
