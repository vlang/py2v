module main

fn main_func() {
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	println(py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item'))
	println((py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item')).str())
	println('items=${py2v_unsupported_sorted_mixed_numeric_set('a set that may hold int beside float or bool keeps the Python type of each item')}')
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
