module main

import math
import strconv

fn clamp(x f64) Py2vNumber {
	return py2v_numeric_extreme1([Py2vNumber(0),
		py2v_numeric_extreme1([Py2vNumber(1), Py2vNumber(x)], -1)], 1)
}

fn report(a int, b f64) {
	m := py2v_numeric_extreme1([Py2vNumber(a), Py2vNumber(b)], 1)
	println(m.str() + ' ' + (py2v_numeric_add1(m, Py2vNumber(int(1)))).str() + ' ' + (py2v_numeric_multiply1(m, Py2vNumber(int(2)), 'minmax_mixed_flow.py:7')).str() + ' ' + (py2v_numeric_subtract1(m, Py2vNumber(int(1)))).str() + ' ' + (py2v_float_text1(py2v_true_div1(m.as_float(), f64(2)))).str())
	println((if py2v_numeric_compare_int1(m, int(3)) == 1 { 'True' } else { 'False' }).str() + ' ' + (if py2v_numeric_compare_float1(m, 4.25) == -1 {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_numeric_compare_int1(m, int(4)) == 0 { 'True' } else { 'False' }).str())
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

fn (value Py2vNumber) as_float() f64 {
	return match value {
		f64 { value }
		int { f64(value) }
	}
}

fn py2v_numeric_add1(a Py2vNumber, b Py2vNumber) Py2vNumber {
	if a is int && b is int { return Py2vNumber(a + b) }
	return Py2vNumber(a.as_float() + b.as_float())
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
}

@[inline]
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
}

fn py2v_numeric_multiply1(a Py2vNumber, b Py2vNumber, site string) Py2vNumber {
	if a is int && b is int { return Py2vNumber(py2v_integer_mul1(a, b, site, 'multiplication')) }
	return Py2vNumber(a.as_float() * b.as_float())
}

fn py2v_numeric_subtract1(a Py2vNumber, b Py2vNumber) Py2vNumber {
	if a is int && b is int { return Py2vNumber(a - b) }
	return Py2vNumber(a.as_float() - b.as_float())
}

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
}

fn main() {
	println('${clamp(0.5)} ${clamp(-2.0)} ${clamp(3.5)}')
	report(4, 4.5)
	report(4, 3.5)
	total := py2v_numeric_add1(py2v_numeric_extreme1([Py2vNumber(2), Py2vNumber(1.5)], 1), py2v_numeric_extreme1([
		Py2vNumber(1),
		Py2vNumber(0.25),
	], 1))
	println(total)
	println('${py2v_numeric_extreme1([Py2vNumber(3), Py2vNumber(2.5)], 1)} ${py2v_numeric_extreme1([
		Py2vNumber(3),
		Py2vNumber(2.5),
	], -1)}')
}
