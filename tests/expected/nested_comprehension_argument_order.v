module main

fn seen(x int) int {
	println(x)
	return x
}

fn pair(x int, y int) int {
	return x + y
}

fn main() {
	println(py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error'))
}
