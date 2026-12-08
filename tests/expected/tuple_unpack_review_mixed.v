module main

fn pair() (int, int) {
	return 10, 20
}

fn main_func() {
	mut y := 2
	py2v_unpack_result1, py2v_unpack_result2 := pair()
	x := py2v_unpack_result1
	y = py2v_unpack_result2
	println('${x} ${y}')
	y = 5
	py2v_unpack_result3, py2v_unpack_result4 := pair()
	y = py2v_unpack_result3
	z := py2v_unpack_result4
	println('${y} ${z}')
}

fn main() {
	main_func()
}
