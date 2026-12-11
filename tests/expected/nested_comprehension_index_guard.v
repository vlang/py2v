module main

// TODO(py2v): 1 except handler(s) need a V Result equivalent:
//   except IndexError (1 stmt)

fn negative(rows [][]int) [][]int {
	return py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error')
	// except handlers are not translated: see the TODO(py2v) note above
	//   except IndexError: 1 statement(s) need an `or { ... }` equivalent
}

fn positive(rows [][]int) [][]int {
	return py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error')
	// except handlers are not translated: see the TODO(py2v) note above
	//   except IndexError: 1 statement(s) need an `or { ... }` equivalent
}

fn indirect(rows [][]int) [][]int {
	return py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error')
}

fn main() {
	println(negative([[10, 20]]))
	println(positive([[10, 20]]))
	println(indirect([[10, 20]]))
	// except handlers are not translated: see the TODO(py2v) note above
	//   except IndexError: 1 statement(s) need an `or { ... }` equivalent
}
