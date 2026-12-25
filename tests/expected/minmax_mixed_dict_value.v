module main

import math
import pyrt
import strconv

type Any = pyrt.Value

fn table(a int, b f64) {
	d := map[string]Any{
		'hi': pyrt.box(py2v_numeric_box1(py2v_numeric_extreme1([Py2vNumber(a), Py2vNumber(b)], 1)))
		'lo': pyrt.box(py2v_numeric_box1(py2v_numeric_extreme1([Py2vNumber(a), Py2vNumber(b)], -1)))
	}
	println((pyrt.str(py2v_map_get1[string, Any](d, 'hi'))).str() + ' ' + (pyrt.str(py2v_map_get1[string, Any](d, 'lo'))).str() + ' ' + (pyrt.str(pyrt.box(d))).str())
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

fn py2v_numeric_box1(value Py2vNumber) pyrt.Value {
	return match value {
		f64 { pyrt.box(value) }
		int { pyrt.box(value) }
	}
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn main() {
	a := 4
	b := 3.5
	d := map[string]Any{
		'k': pyrt.box(py2v_numeric_box1(py2v_numeric_extreme1([Py2vNumber(a), Py2vNumber(b)], 1)))
	}
	println(pyrt.str(py2v_map_get1[string, Any](d, 'k')))
	table(4, 3.5)
	table(4, 4.5)
}
