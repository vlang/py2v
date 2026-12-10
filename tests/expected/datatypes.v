module main

import pyrt

// TODO(py2v): no V equivalent for import adt
// Provide one in python_to_v_import (types.v) or port the module.

type Any = pyrt.Value

pub struct IntListNonEmpty {
pub mut:
	first int
	rest  &IntList
}

pub struct IntList {
pub mut:
	none_2         Any
	rest_2         &IntListNonEmpty
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a IntList) py2v_equal1(b IntList) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a IntList) == (b IntList) bool {
	return a.py2v_equal1(b)
}
