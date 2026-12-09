module main

import strconv

pub struct P_struct {
pub mut:
	x f64
}

fn (self P_struct) str() string {
	return 'P(x=${py2v_float_field_text1(self.x)})'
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

fn py2v_float_field_text1(value f64) string {
	text := py2v_float_text1(value)
	if text.ends_with('.0') || text.contains('e+') {
		panic('py2v_unsupported_class_text_float_origin: a float field holds an integral value, which Python prints without .0 if it is an int')
	}
	return text
}

fn main() {
	println(P_struct{
		x: 2.5
	})
	println(P_struct{
		x: 2
	})
}
