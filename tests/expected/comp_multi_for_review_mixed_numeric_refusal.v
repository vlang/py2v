module main

fn main_func() {
	println(py2v_unsupported_sorted_mixed_numeric_set('mixed integer and float set literals require preservation of Python numeric identity'))
}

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
	main_func()
}
