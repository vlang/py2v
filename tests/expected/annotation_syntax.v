module main

import pyrt

type Any = pyrt.Value

pub struct Settings {
pub mut:
	labels         []string = ['left', 'right']
	kind           Any      = int
	limit          int      = 3
	py2v_identity1 []u8     = [u8(0)]
}

pub fn (a Settings) py2v_equal1(b Settings) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Settings) == (b Settings) bool {
	return a.py2v_equal1(b)
}

fn sentinel_map(values map[string]Any) map[string]Any {
	return values
}

fn class_argument(factory Any) Any {
	return factory(3)
}
