module main

import pyrt

fn implicit_keys() bool {
	codes := {
		'KEY': 1
	}
	return 'KEY' in codes
}

fn explicit_keys() bool {
	codes := {
		'KEY': 1
	}
	return 'KEY' in codes.keys()
}

fn dict_values() bool {
	codes := {
		'KEY': 1
	}
	return 1 in codes.keys().map(codes[it])
}

fn return_dict_index_str(key string) int {
	codes := {
		'KEY': 1
	}
	return py2v_map_get1[string, int](codes, key)
}

fn return_dict_index_int(key int) string {
	codes := {
		1: 'one'
	}
	return py2v_map_get1[int, string](codes, key)
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn main() {
	assert implicit_keys()
	assert explicit_keys()
	assert dict_values()
	assert return_dict_index_str('KEY') == 1
	assert return_dict_index_int(1) == 'one'
	println('OK')
}
