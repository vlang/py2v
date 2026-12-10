module main

import math
import strconv

fn power(x f64, y f64) f64 {
	return py2v_math_pow1(x, y)
}

fn py2v_math_pow1(x f64, y f64) f64 {
	power := math.pow(x, y)
	if math.is_finite(x) && math.is_finite(y) && !math.is_finite(power) {
		if math.is_nan(power) || x == 0 {
			panic('ValueError: math domain error')
		}
		panic('OverflowError: math range error')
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
	println('${py2v_float_text1(py2v_math_pow1(2, 3))} ${py2v_float_text1(py2v_math_pow1(2.0, -1))} ${py2v_float_text1(py2v_math_pow1(4, 0.5))} ${py2v_float_text1(power(9.0, 0.5))}')
	println(py2v_float_text1(power(0.0, -1.0)))
}
