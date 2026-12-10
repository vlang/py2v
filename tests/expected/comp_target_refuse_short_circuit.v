module main

import arrays

@[inline]
fn py2v_integer_floor_div1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer division or modulo by zero') }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return a / b - int(adjust)
}

fn main() {
	xs := [4, 0]
	ys := [2, 0]
	println(if arrays.group(xs, ys).map(py2v_integer_floor_div1(a, b, 'comp_target_refuse_short_circuit.py:5') > 1).any(it) {
		'True'
	} else {
		'False'
	})
	println(if arrays.group(ys, xs).map(py2v_integer_floor_div1(a, b, 'comp_target_refuse_short_circuit.py:6') > 1).all(it) {
		'True'
	} else {
		'False'
	})
}
