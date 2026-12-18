module main

pub struct Pair {
}

fn (self Pair) extend(a int, b int) int {
	return a - b
}

fn main() {
	mut xs := [1, 2]
	py2v_unsupported_extend_arguments('list.extend takes exactly one positional argument')
	py2v_unsupported_extend_arguments('unsupported keyword or starred arguments on extend')
	mut p := Pair{}
	println(py2v_unsupported_extend_arguments('unsupported keyword or starred arguments on extend'))
}
