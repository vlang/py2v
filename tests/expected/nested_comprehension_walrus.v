module main

fn outer() {
	values := py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error')
	println('${values} ${last}')
}

fn inner() {
	values := py2v_unsupported_nested_comprehension('an enclosed comprehension reads this loop name, which needs one loop over an array, an element of a known type and no call changing a captured value or returning an error')
	println('${values} ${last}')
}

fn main() {
	outer()
	inner()
}
