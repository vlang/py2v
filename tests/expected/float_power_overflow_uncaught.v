module main

import math
import strconv

fn power(a f64, b f64) f64 {
	return py2v_float_pow1(a, b)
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

fn main() {
	println(py2v_float_text1(power(10.0, 308.0)))
	println(py2v_float_text1(power(1e+200, 2.0)))
	println('not reached')
}
