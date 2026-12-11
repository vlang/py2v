module main

import arrays
import math
import strconv
import pyrt

type Any = pyrt.Value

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

fn py2v_float_sum1(values []f64, start f64, integer_start bool) f64 {
	mut total := start
	mut correction := 0.0
	mut first := 0
	if integer_start && values.len > 0 {
		total += values[0]
		first = 1
	}
	for value in values[first..] {
		next := total + value
		correction += if math.abs(total) >= math.abs(value) {
			(total - next) + value
		} else {
			(value - next) + total
		}
		total = next
	}
	return if correction != 0.0 && !math.is_inf(correction, 0) && !math.is_nan(correction) {
		total + correction
	} else {
		total
	}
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

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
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

fn py2v_float_mod1(a f64, b f64) f64 {
	if b == 0 { panic('float modulo by zero') }
	mut r := math.fmod(a, b)
	if r != 0 {
		if (r < 0) != (b < 0) { r += b }
	} else {
		r = math.copysign(0.0, b)
	}
	return r
}

fn main() {
	fs := [1.5, 2.0]
	gs := [2.0, 0.5, 3.0]
	println(py2v_float_text1(py2v_float_sum1(arrays.group(fs, gs).map(f * py2v_float_pow1(g, 2)), 0.0, true)))
	println(arrays.group(gs, fs).map(py2v_true_div1(f, py2v_float_pow1(g, 2))))
	zeros := [0.0]
	ones := [1.0]
	println(arrays.group(ones, zeros).map(py2v_true_div1(a, b)))
	println((fn () [][]Any {
		mut r := [][]Any{}
		for i, v in zeros { r << [Any(i), v] }
		return r
	}()).map(py2v_float_pow1(x, -1)))
	negatives := [-1.0]
	println((fn () [][]Any {
		mut r := [][]Any{}
		for i, v in negatives { r << [Any(i), v] }
		return r
	}()).map(py2v_float_pow1(x, 0.5)))
	xs := [4, 1]
	ys := [2, 0]
	println(if arrays.group(xs, ys).map(py2v_true_div1(a, b) > 1).any(it) {
		'True'
	} else {
		'False'
	})
	minus := [-1]
	println(arrays.group(zeros, minus).map(py2v_float_pow1(a, b)))
	println('${arrays.group(ones, zeros).map(py2v_float_floor_div1(a, b))} ${arrays.group(ones, zeros).map(py2v_float_mod1(f64(a), f64(b)))}')
}
