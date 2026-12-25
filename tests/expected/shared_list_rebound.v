module main

import arrays

fn collect(n int, py2v_items_in1 []int) {
	mut items := py2v_items_in1.clone()
	items = arrays.append[int](items, [n])
	println(items)
}

fn main() {
	py2v_default_2 := []int{}
	py2v_default_1 := 10
	collect(1, py2v_default_2)
	collect(2, py2v_default_2)
	other := [3]
	collect(4, other)
	println(other)
	println(py2v_default_1)
}
