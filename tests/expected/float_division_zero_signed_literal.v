module main

import strconv
import pyrt

type Any = pyrt.Value

pub struct Scale {
pub mut:
	value          Any  = py2v_unsupported_zero_division('a float division by zero raises a catchable Python ZeroDivisionError')
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Scale) py2v_equal1(b Scale) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Scale) == (b Scale) bool {
	return a.py2v_equal1(b)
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
	println('start')
	println(py2v_float_text1(Scale{}.value))
}
