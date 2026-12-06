module main

import pyrt

type Any = pyrt.Value

fn dyn(x Any) Any {
	return pyrt.plus(x, pyrt.box(3))
}

fn search_py(values []Any) ! {
	println(py2v_dynamic_list_index1(values, 5)!)
}

fn py2v_dynamic_list_index1[T, U](items T, needle U) !int {
	return pyrt.to_int(pyrt.call_method(pyrt.box(items), 'index', [pyrt.box(needle)])!)
}

fn py2v_entry1() ! {
	search_py([dyn(2), 5, 9].map(Any(it)))!
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
