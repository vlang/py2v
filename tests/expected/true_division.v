module main

import strconv
import math

fn ratio(part int, whole int) f64 {
	return py2v_true_div1(part, whole)
}

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
}

fn py2v_float_text1[T](value T) string {
	$if T is $float {
		scientific := strconv.f64_to_str(f64(value), 16)
		marker := scientific.index('e') or { return scientific.trim_left('+') }
		exponent := scientific[marker + 1..].int()
		if exponent < -4 || exponent >= 16 {
			return scientific
		}
		sign := if scientific.starts_with('-') { '-' } else { '' }
		digits := scientific[sign.len..marker].replace('.', '')
		point := exponent + 1
		if point <= 0 {
			return sign + '0.' + '0'.repeat(-point) + digits
		}
		if point >= digits.len {
			return sign + digits + '0'.repeat(point - digits.len) + '.0'
		}
		return sign + digits[..point] + '.' + digits[point..]
	} $else {
		return value.str()
	}
}

fn py2v_float_pow1(a f64, b f64) f64 {
	if a == 0 && b < 0 && math.is_finite(b) {
		panic('ZeroDivisionError: zero to a negative power')
	}
	if a < 0 && math.is_finite(a) && math.is_finite(b) && b != math.floor(b) {
		panic('py2v_unsupported_complex_power: a negative float to a fractional power is a Python complex number')
	}
	power := math.pow(a, b)
	if math.is_inf(power, 0) && math.is_finite(a) && math.is_finite(b) {
		panic("OverflowError: (34, 'Numerical result out of range')")
	}
	return power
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

@[inline]
fn py2v_integer_floor_div1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer division or modulo by zero') }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return a / b - int(adjust)
}

fn main() {
	a := 7
	b := 2
	x := 2.5
	println(py2v_float_text1(py2v_true_div1(a, b)))
	println(py2v_float_text1(f64(a) / 2))
	println(py2v_float_text1(f64(7) / 2))
	println(py2v_float_text1(f64(a) / -2))
	println(py2v_float_text1(py2v_true_div1(f64(-a), b)))
	println(py2v_float_text1(py2v_true_div1(f64(~a), b)))
	println(py2v_float_text1(py2v_true_div1(f64(a + 1), b)))
	println(py2v_float_text1(py2v_true_div1(a, f64(b + 1))))
	println(py2v_float_text1(py2v_true_div1(py2v_true_div1(a, b), f64(b))))
	println(py2v_float_text1(math.floor(py2v_true_div1(a, b) / 1)))
	println(py2v_float_text1(py2v_float_pow1(2, py2v_true_div1(a, b))))
	println(py2v_float_text1(py2v_true_div1(f64([1, 2, 3].len), b)))
	println(py2v_float_text1(py2v_true_div1(f64(py2v_integer_power1(b, 3, 'true_division.py:20')), a)))
	half := py2v_true_div1(a, b)
	println(py2v_float_text1(half + 1))
	println(py2v_float_text1(ratio(1, 4)))
	println(py2v_float_text1(py2v_true_div1(f64(a), x)))
	println(py2v_float_text1(py2v_true_div1(x, f64(b))))
	println(py2v_integer_floor_div1(a, b, 'true_division.py:26'))
	share := fn (a int, b int) int {
		return a / b
	}
	println(int(share(8, 2)))
	whole := fn () int {
		return int(py2v_true_div1(f64([1, 2, 3, 4].len), f64([5].len)))
	}
	println(whole())
	println(py2v_float_text1(f64(a) / 1 / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1) / f64(1)))
}
