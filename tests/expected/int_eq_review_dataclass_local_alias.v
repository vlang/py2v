module main

import pyrt

type Any = pyrt.Value

pub struct ZeroEq {
pub mut:
	value          Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a ZeroEq) py2v_equal1(b ZeroEq) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a ZeroEq) == (b ZeroEq) bool {
	return a.py2v_equal1(b)
}

fn same_zero_eq(left ZeroEq, right ZeroEq) bool {
	return left.py2v_equal1(right)
}

pub struct Local {
pub mut:
	value Any
}

pub fn (a Local) py2v_equal1(b Local) bool {
	return pyrt.eq(a.value, b.value)
}

pub fn (a Local) == (b Local) bool {
	return a.py2v_equal1(b)
}

fn make_local() bool {
	// pass
	return Local{
		value: 5
	} == Local{
		value: 5
	}
}

fn main() {
	println([(if same_zero_eq(ZeroEq{
		value: 5
	}, ZeroEq{
		value: 5
	}) {
		'True'
	} else {
		'False'
	}).str(), (if make_local() { 'True' } else { 'False' }).str()].join(' '))
}
