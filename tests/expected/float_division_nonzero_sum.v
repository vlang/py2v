module main

import math
import strconv

fn integral(coefficients []f64) []f64 {
	mut result := [0.0].repeat(math.max(0, int(coefficients.len + 1)))
	py2v_range_stop1 := int(coefficients.len)
	for i in int(0) .. py2v_range_stop1 {
		result[i + 1] = coefficients[i] / f64(i + 1)
	}
	return result
}

fn smoothed(values []f64, total f64) f64 {
	return total / f64(values.len + 1)
}

fn buckets(values []f64, width f64) f64 {
	return py2v_float_floor_div1(width, f64(2 + values.len))
}

fn shrink(count int) []f64 {
	mut levels := [3.0].repeat(math.max(0, int(count)))
	py2v_range_stop2 := int(count)
	for i in int(1) .. py2v_range_stop2 {
		levels[i] /= i + 1
	}
	return levels
}

fn shifted(total f64, n int) f64 {
	return py2v_true_div1(total, f64(n + 1))
}

fn lowered(total f64, n int) f64 {
	return py2v_true_div1(total, f64([n].len - 1 + n))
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

fn main() {
	println('${integral([3.0, 2.0, 1.0])} ${py2v_float_text1(smoothed([], 3.0))} ${py2v_float_text1(smoothed([1.0], 3.0))} ${py2v_float_text1(buckets([1.0], 7.0))}')
	println('${shrink(3)} ${py2v_float_text1(shifted(3.0, 2))} ${py2v_float_text1(shifted(3.0, -2))} ${py2v_float_text1(lowered(3.0, 2))}')
}
