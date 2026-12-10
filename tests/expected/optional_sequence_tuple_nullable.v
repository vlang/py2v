module main

import math

fn half(n int) ?int {
	return if math.modulo_floored[int](n, 2) == 0 {
		math.divide_floored[int](n, 2).quot
	} else {
		none
	}
}

fn halves() (?int, ?int) {
	return half(2), half(3)
}

fn main() {
	println(py2v_unsupported_optional_sequence_text('V shows a set, a tuple or bytes that may be None as a list'))
}
