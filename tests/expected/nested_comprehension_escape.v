module main

fn py2v_distinct1[T](a []T) []T {
	mut b := []T{cap: a.len}
	for v in a {
		if v !in b {
			b << v
		}
	}
	return b
}

fn main() {
	println([]int{len: 3, init: index}.map(fn (py2v_comp_item1 int) []int {
		return py2v_distinct1(py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error'))
	}))
	println(py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error').map(it.clone()))
}
