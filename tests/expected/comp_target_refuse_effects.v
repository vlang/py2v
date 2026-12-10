module main

import pyrt

type Any = pyrt.Value

fn grow(value int) int {
	py2v_unsupported_list_identity1() // py2v: grow: 11: a call may resize or reorder the list during iteration; this is not supported
}

// py2v: module-level list refusal: <module@3>: 11: a call may resize or reorder the list during iteration; this is not supported

// py2v: module-level list refusal: <module@11>: 11: a call may resize or reorder the list during iteration; this is not supported

// py2v: module-level list refusal: <module@12>: 11: a call may resize or reorder the list during iteration; this is not supported

const py2v_list_identity_module_guard1 = py2v_unsupported_list_identity_module1()

@[noreturn]
fn py2v_unsupported_list_identity1() {
	panic('py2v_unsupported_list_identity: list aliases cannot be preserved')
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
}

fn py2v_integer_power1(a int, b int, site string) int {
	if b < 0 { panic('py2v_unsupported_integer_power: a negative exponent needs a float result') }
	mut base, mut exponent := a, b
	mut result := 1
	for exponent != 0 {
		if exponent & 1 != 0 {
			result = py2v_integer_mul1(result, base, site, 'power')
		}
		exponent >>= 1
		if exponent != 0 {
			base = py2v_integer_mul1(base, base, site, 'power')
		}
	}
	return result
}

fn main() {
	mut xs := [1, 2, 3]
	println((fn () [][]Any {
		mut r := [][]Any{}
		for i, v in xs { r << [Any(i), v] }
		return r
	}()).filter(i < 5).map(py2v_integer_power1(grow(x), i, 'comp_target_refuse_effects.py:11')))
	println(xs)
}
