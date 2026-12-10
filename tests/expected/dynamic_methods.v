module main

import pyrt

type Any = pyrt.Value

fn describe_py(record Any, mut words []string) !int {
	name := pyrt.call_method(pyrt.box(record), 'get', [pyrt.box('name'), pyrt.box('nobody')])!
	tags := pyrt.call_method(pyrt.box(record), 'get', [pyrt.box('tags')])!
	if pyrt.truth(tags) {
		println((pyrt.str(pyrt.call_method(pyrt.box(name), 'upper', [])!)).str() + ' ' + (pyrt.length(tags)).str())
	} else {
		println('${pyrt.str(name)} no tags')
	}
	if pyrt.truth(pyrt.call_method(pyrt.box(record), 'get', [pyrt.box('missing')])!) {
		println('unexpected')
	}
	words << 'end'
	for key in pyrt.elements(pyrt.call_method(pyrt.box(record), 'keys', [])!) {
		println(pyrt.str(key))
	}
	return words.len
}

fn first_word(text string) Any {
	parts := text.trim(' \t\n\r\u000b\u000c\u001c\u001d\u001e\u001f\u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000').split(' ')
	return parts[0]
}

fn count_of(items []int, wanted int) Any {
	return items.count(it == wanted) + 1
}

fn py2v_entry1() ! {
	println(describe_py(pyrt.box(map[string]Any{
		'name': pyrt.box('ada')
		'tags': pyrt.box([pyrt.box('x'), pyrt.box('y')])
	}), mut ['a'])!)
	println(describe_py(pyrt.box(map[string]Any{
		'tags': pyrt.empty_list()
	}), mut ['a', 'b'])!)
	println(pyrt.str(first_word('  hello there ')))
	println(pyrt.str(count_of([1, 2, 1], 1)))
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
