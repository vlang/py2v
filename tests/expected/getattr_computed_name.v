module main

import pyrt

type Any = pyrt.Value

pub struct Args {
pub mut:
	a_bin          string
	only           []Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Args) py2v_equal1(b Args) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Args) == (b Args) bool {
	return a.py2v_equal1(b)
}

fn (mut self Args) init() {
	self.a_bin = 'x'
	self.only = []Any{}
}

pub fn py2v_new_args() Args {
	mut py2v_instance := Args{}
	py2v_instance.init()
	return py2v_instance
}

fn main() {
	originals := ['a']
	args := py2v_new_args()
	selected := args.only || originals.filter(py2v_unsupported_getattr_by_computed_name(args, '${it}_bin'))
	println((args.a_bin).str() + ' ' + (if (typeof(args.only).name != '') {
		'True'
	} else {
		'False'
	}).str())
	name := 'a_bin'
	py2v_unsupported_setattr_by_computed_name(args, name, 'y')
	println(py2v_unsupported_getattr_by_computed_name(args, name, none))
}
