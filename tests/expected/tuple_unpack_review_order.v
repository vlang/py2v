module main

fn pair() (int, int) {
	return 1, 2
}

fn main_func() {
	mut xs := [9, 9, 9]
	mut i := 0
	println('${i} ${xs}')
	py2v_unpack_result1, py2v_unpack_result2 := pair()
	i = py2v_unpack_result1
	xs[i] = py2v_unpack_result2
	println('${i} ${xs}')
	mut j := 5
	py2v_unpack_result3, py2v_unpack_result4 := pair()
	j = py2v_unpack_result3
	k := py2v_unpack_result4
	println('${j} ${k}')
}

fn main() {
	main_func()
}
