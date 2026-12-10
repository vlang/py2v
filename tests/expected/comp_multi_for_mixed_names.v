module main

fn show(xs []f64) {
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
}

fn pair(x f64, y f64) {
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
}

fn main_func() {
	whole := [1, 2]
	mixed := [1, 2.5]
	mut grown := [1.5, 2.5]
	grown << 1
	declared := [f64(3), 4]
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	show([1, 2.5])
	pair(1, 2.5)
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
