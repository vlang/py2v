module main

import math
import strconv

fn floored(a f64, b f64) f64 {
	return py2v_float_floor_div1(a, b)
}

fn py2v_float_floor_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('ZeroDivisionError: division by zero')
	}
	remainder := math.fmod(a, b)
	mut quotient := (a - remainder) / b
	if remainder != 0 && (remainder < 0) != (b < 0) { quotient-- }
	if quotient == 0 { return math.copysign(0.0, a / b) }
	floored := math.floor(quotient)
	return if quotient - floored > 0.5 { floored + 1.0 } else { floored }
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
	println(py2v_float_text1(floored(7.0, 2.0)))
	println(py2v_float_text1(floored(7.0, -0.0)))
	println('not reached')
}
