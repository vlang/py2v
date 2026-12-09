module main

import pyrt

fn bars_py(text string) ! {
	println(pyrt.to_str(pyrt.join(pyrt.box(pyrt.box('|')), pyrt.box(text))!))
}

fn glue_py(text string) ! {
	println(pyrt.to_str(pyrt.join(pyrt.box(pyrt.box('')), pyrt.box(text))!))
}

fn pair(first string, second string) {
	println([first, second].join('|'))
}

fn py2v_entry1() ! {
	bars_py('aβ')!
	bars_py('á😀')!
	bars_py('')!
	bars_py('z')!
	glue_py('aβ')!
	glue_py('z')!
	pair('a', 'β')
	pair('', 'x')
}

fn main() {
	py2v_entry1() or { pyrt.fail(err) }
}
