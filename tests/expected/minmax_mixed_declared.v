module main

import math
import strconv

fn two() int {
	return 2
}

fn half() f64 {
	return 0.5
}

fn pair(a int, b f64) {
	println('${py2v_numeric_extreme1([Py2vNumber(a), Py2vNumber(b)], 1)} ${py2v_numeric_extreme1([
		Py2vNumber(a),
		Py2vNumber(b),
	], -1)} ${py2v_numeric_extreme1([Py2vNumber(b), Py2vNumber(a)], 1)} ${py2v_numeric_extreme1([
		Py2vNumber(b),
		Py2vNumber(a),
	], -1)}')
}

type Py2vNumber = f64 | int

fn (value Py2vNumber) str() string {
	return match value {
		f64 { py2v_float_text1(value) }
		int { value.str() }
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

fn py2v_numeric_compare_float1(value Py2vNumber, other f64) int {
	if math.is_nan(other) { return 2 }
	if value is f64 {
		if math.is_nan(value) { return 2 }
		return int(value > other) - int(value < other)
	}
	if other >= 9223372036854775808.0 { return -1 }
	if other < -9223372036854775808.0 { return 1 }
	whole := int(other)
	signed := value as int
	if signed != whole { return int(signed > whole) - int(signed < whole) }
	return int(f64(whole) > other) - int(f64(whole) < other)
}

fn py2v_numeric_compare_int1(value Py2vNumber, other int) int {
	if value is int { return int(value > other) - int(value < other) }
	result := py2v_numeric_compare_float1(Py2vNumber(other), value as f64)
	return if result == 2 { 2 } else { -result }
}

fn py2v_numeric_compare1(a Py2vNumber, b Py2vNumber) int {
	return match b {
		f64 { py2v_numeric_compare_float1(a, b) }
		int { py2v_numeric_compare_int1(a, b) }
	}
}

fn py2v_numeric_extreme1(values []Py2vNumber, want int) Py2vNumber {
	mut best := values[0]
	for value in values[1..] {
		if py2v_numeric_compare1(value, best) == want { best = value }
	}
	return best
}

fn main() {
	count := 3
	ratio := 2.5
	println('${py2v_numeric_extreme1([Py2vNumber(two()), Py2vNumber(2.25)], 1)} ${py2v_numeric_extreme1([
		Py2vNumber(two()),
		Py2vNumber(1.75),
	], -1)}')
	println('${py2v_numeric_extreme1([Py2vNumber(two()), Py2vNumber(half())], 1)} ${py2v_numeric_extreme1([
		Py2vNumber(half()),
		Py2vNumber(two()),
	], -1)}')
	println('${py2v_numeric_extreme1([Py2vNumber(count), Py2vNumber(ratio)], 1)} ${py2v_numeric_extreme1([
		Py2vNumber(count),
		Py2vNumber(ratio),
	], -1)} ${py2v_numeric_extreme1([Py2vNumber(ratio), Py2vNumber(count)], 1)} ${py2v_numeric_extreme1([
		Py2vNumber(ratio),
		Py2vNumber(count),
	], -1)}')
	pair(4, 4.5)
	pair(-1, -1.5)
	pair(2, 2.0)
	pair(-3, 0.25)
}
