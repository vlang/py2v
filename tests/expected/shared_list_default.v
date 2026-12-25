module main

import pyrt

fn collect(value int, py2v_items_in1 &pyrt.ListRef[int]) {
	mut items := unsafe { py2v_items_in1 }
	mut view := items
	view.items << value
	items.items << value + 1
	println(items.items.str())
}

fn main() {
	py2v_default_1 := pyrt.list_ref[int]([0])
	collect(1, py2v_default_1)
	collect(7, pyrt.list_ref[int]([9]))
	collect(3, py2v_default_1)
}
