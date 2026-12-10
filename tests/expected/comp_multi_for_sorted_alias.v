module main

fn ident(xs []int) []int {
	return xs
}

fn f(xs []int) {
	println(py2v_unsupported_shadowed_sorted('a program binding named sorted must not be treated as the builtin'))
}

fn main() {
	sorted := ident
	f([1, 2, 1])
}
