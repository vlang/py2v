module main

import math

fn reverse_bits(py2v_number_in1 int) string {
	mut number := py2v_number_in1
	if !true {
		return 'cannot reverse an object of type int'
	}
	mut bits := ''
	for _ in int(0) .. int(8) {
		bits += (math.modulo_floored[int](number, 2)).str()
		number = number >> 1
	}
	return bits
}

fn check_id(input_str string) string {
	if !true {
		return "Expected str as input, found <class 'str'>"
	}
	return py2v_bool_text1((input_str.len > 0 && input_str.bytes().all(fn (c u8) bool {
		return c.is_digit()
	})))
}

fn describe(count int, label string, flag bool) string {
	names := 'int str bool'
	return names + ": <class 'str'> <class 'int'> " + 'bool'
}

fn py2v_bool_text1(value bool) string {
	return if value { 'True' } else { 'False' }
}

fn main() {
	println((reverse_bits(9)).str() + ' ' + (check_id('123')).str())
	println(describe(3, 'a', true))
}
