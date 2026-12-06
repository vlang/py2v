module main

import pyrt

// TODO(py2v): no V equivalent for import adt
// Provide one in python_to_v_import (types.v) or port the module.

type Any = pyrt.Value

pub struct OpType {
pub mut:
	add            Any
	mul            Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a OpType) py2v_equal1(b OpType) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a OpType) == (b OpType) bool {
	return a.py2v_equal1(b)
}
