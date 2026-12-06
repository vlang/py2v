module main

import pyrt

// TODO(py2v): no V equivalent for import py2v_fixture_missing_dependency
// Provide one in python_to_v_import (types.v) or port the module.

// TODO(py2v): 1 except handler(s) need a V Result equivalent:
//   except ImportError (1 stmt)

type Any = pyrt.Value

pub struct Wrapper {
pub mut:
	value          Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Wrapper) py2v_equal1(b Wrapper) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Wrapper) == (b Wrapper) bool {
	return a.py2v_equal1(b)
}

fn from_context_py(value Any) !string {
	return pyrt.to_str(pyrt.call_method(pyrt.box(value), 'upper', [])!)
}

fn lookup_py() !Any {
	return pyrt.untranslated_import('py2v_fixture_missing_dependency.make')!
}

fn py2v_entry1() ! {
	// except handlers are not translated: see the TODO(py2v) note above
	//   except ImportError: 1 statement(s) need an `or { ... }` equivalent
	println(from_context_py('ready')!)
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
