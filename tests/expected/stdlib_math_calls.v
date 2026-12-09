module main

import math
import strconv

fn close(x f64, y f64) bool {
	println(if py2v_math_isclose1(x, y, 0.25, 0.0, true) { 'True' } else { 'False' })
	return py2v_math_isclose1(x, y, 1e-9, 0.0, false)
}

fn py2v_math_ceil(x int) int {
	return x + 100
}

fn py2v_math_isclose1(a f64, b f64, first f64, second f64, absolute_first bool) bool {
	rel, abs := if absolute_first { second, first } else { first, second }
	if rel < 0 || abs < 0 {
		panic('math.isclose tolerances must be non-negative')
	}
	if a == b {
		return true
	}
	if math.is_inf(a, 0) || math.is_inf(b, 0) {
		return false
	}
	diff := math.abs(b - a)
	return diff <= math.abs(rel * b) || diff <= math.abs(rel * a) || diff <= abs
}

fn py2v_math_ceil1[T](x T) int {
	$if T is bool {
		return if x { 1 } else { 0 }
	} $else $if T is int {
		return x
	} $else $if T is i64 {
		if x < i64(math.minof[int]()) || x > i64(math.maxof[int]()) {
			panic('math.ceil result is outside native int range')
		}
		return int(x)
	} $else $if T is f64 {
		rounded := math.ceil(x)
		limit := -f64(math.minof[int]())
		if !(rounded >= -limit && rounded < limit) {
			panic('math.ceil result is outside native int range')
		}
		return int(rounded)
	} $else {
		$compile_error('math.ceil requires a native int or float')
	}
}

fn py2v_math_trunc1[T](x T) int {
	$if T is bool {
		return if x { 1 } else { 0 }
	} $else $if T is int {
		return x
	} $else $if T is i64 {
		if x < i64(math.minof[int]()) || x > i64(math.maxof[int]()) {
			panic('math.trunc result is outside native int range')
		}
		return int(x)
	} $else $if T is f64 {
		rounded := math.trunc(x)
		limit := -f64(math.minof[int]())
		if !(rounded >= -limit && rounded < limit) {
			panic('math.trunc result is outside native int range')
		}
		return int(rounded)
	} $else {
		$compile_error('math.trunc requires a native int or float')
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

fn main() {
	println('${py2v_math_ceil1(f64(7) / 2) + 1} ${py2v_math_trunc1(-1.9)} ${py2v_float_text1(math.f64_from_bits(math.f64_bits(-1.5) & u64(0x7fff_ffff_ffff_ffff)))} ${py2v_math_ceil(1)}')
	println((py2v_math_ceil1(i64(9007199254740993))).str() + ' ' + (if close(1.0, 1.2) {
		'True'
	} else {
		'False'
	}).str())
}
