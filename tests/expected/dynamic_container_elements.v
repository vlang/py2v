module main

import pyrt

type Any = pyrt.Value

fn list_element_py(rows []Any) ! {
	println(pyrt.str(pyrt.call_method(pyrt.box(pyrt.item_at(rows[0], pyrt.box('name'))), 'strip', [])!))
	name := pyrt.item_at(rows[0], pyrt.box('name'))
	println(pyrt.length(name))
	println(pyrt.str(pyrt.slice_of(name, pyrt.box(1), pyrt.box(3))))
}

fn dict_element_py(record map[string]Any) ! {
	names := py2v_map_get1[string, Any](record, 'names')
	println(pyrt.str(pyrt.call_method(pyrt.box(pyrt.item_at(names, pyrt.box(0))), 'upper', [])!))
	for name in pyrt.elements(names) {
		println(pyrt.str(pyrt.call_method(pyrt.box(name), 'strip', [])!))
	}
}

fn typed_element(names []string) string {
	return names[0].trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000')
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn py2v_entry1() ! {
	list_element_py([pyrt.box(map[string]Any{
		'name': pyrt.box(' ada ')
	})].map(Any(it)))!
	dict_element_py(map[string]Any{
		'names': pyrt.box([pyrt.box(' ada '), pyrt.box(' bob ')])
	})!
	println(typed_element([' typed ']))
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
