module main

import arrays
import math

fn hi(a int, b f64) {
	println((py2v_generic_mod1(arrays.max([a, b]) or { panic('!') }, 3, 'minmax_mixed_modulo.py:2')).str() + ' ' + (math.divide_floored(arrays.max([
		a,
		b,
	]) or { panic('!') }, 3).quot).str())
}

fn lo(a int, b f64) {
	println((py2v_generic_mod1(arrays.min([a, b]) or { panic('!') }, 3, 'minmax_mixed_modulo.py:6')).str() + ' ' + (math.divide_floored(arrays.min([
		a,
		b,
	]) or { panic('!') }, 3).quot).str())
}

@[inline]
fn py2v_integer_mod1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer modulo by zero') }
	if b == -1 { return 0 }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return if adjust { r + b } else { r }
}

fn py2v_generic_mod1[T](a T, b T, site string) T {
	$if T is $float {
		if b == 0 { panic('float modulo by zero') }
		mut r := math.fmod(f64(a), f64(b))
		if r != 0 {
			if (r < 0) != (b < 0) { r += f64(b) }
		} else {
			r = math.copysign(0.0, f64(b))
		}
		return T(r)
	} $else $if T is u64 {
		return a % b
	} $else $if T is $int {
		return T(py2v_integer_mod1(int(a), int(b), site))
	} $else {
		return a % b
	}
}

fn main() {
	hi(7, 2.5)
	lo(-7, 2.5)
	a := 4
	b := 3.5
	println((py2v_generic_mod1(arrays.max([a, b]) or { panic('!') }, 2, 'minmax_mixed_modulo.py:13')).str() + ' ' + (math.divide_floored(arrays.max([
		a,
		b,
	]) or { panic('!') }, 2).quot).str())
}
