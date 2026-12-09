module main

fn pair() (int, int) {
	return 7, 8
}

fn main_func() {
	mut xs := [0, 0, 0]
	py2v_unpack_result1, py2v_unpack_result2 := pair()
	xs[0] = py2v_unpack_result1
	xs[1] = py2v_unpack_result2
	println(xs)
	py2v_unpack_result3, py2v_unpack_result4 := pair()
	xs[2] = py2v_unpack_result3
	xs[0] = py2v_unpack_result4
	println(xs)
}

fn main() {
	main_func()
}
