@[has_globals]
module main

import math
import strconv

pub struct Range {
pub mut:
	low int = 3
}

fn shifted(high int) int {
	return high + 1
}

fn bump() {
	// global level: prefer mut parameter or struct field over __global
	level := 7
}

fn show() {
	println('${colors[0]} ${bounds[0]} ${levels[levels.len - 1]} ${firsts} ${seconds} ${grid} ${lates}')
	println('${py2v_container_text1(flags)} ${quoted} ${py2v_float_tuple_text1(rates)} ${odds} ${py2v_float_text1(share)} ${py2v_float_text1(inverse_rate)} ${doubled} ${dashes}')
}

fn py2v_distinct1[T](a []T) []T {
	mut b := []T{cap: a.len}
	for v in a {
		if v !in b {
			b << v
		}
	}
	return b
}

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
}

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

fn py2v_integer_power1(a int, b int, site string) int {
	if b < 0 { panic('py2v_unsupported_integer_power: a negative exponent needs a float result') }
	mut base, mut exponent := a, b
	mut result := 1
	for exponent != 0 {
		if exponent & 1 != 0 {
			result = py2v_integer_mul1(result, base, site, 'power')
		}
		exponent >>= 1
		if exponent != 0 {
			base = py2v_integer_mul1(base, base, site, 'power')
		}
	}
	return result
}

fn py2v_container_text1[T](value T) string {
	$if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is int || T is i64 || T is u64 {
		return value.str()
	} $else $if T is string {
		return py2v_quoted_text1(value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_container_text1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_container_text1(key) + ': ' + py2v_container_text1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else {
		$compile_error('py2v_unsupported_container_text: Python text of a list or dict needs bool, int or str items')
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

fn py2v_float_tuple_text1[T](values T) string {
	mut items := []string{cap: values.len}
	for value in values {
		items << py2v_float_text1(value)
	}
	trailing := if items.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
}

fn main() {
	mut red := 0
	white := 1
	colors := [red, white]
	red = 5
	mut low := 1
	high := 9
	bounds := [low, high]
	level := 2
	levels := [level, level + 1]
	first := 1
	mut firsts := [first, 2]
	seconds := [first, 3]
	alias := seconds
	row := 0
	grid := [[row], [1]]
	switch := true
	flags := [switch, false]
	quote := "it's"
	quoted := [quote, 'b']
	rate := 0.5
	rates := [rate, 1.5]
	one := 1
	odds := py2v_distinct1([one, 3])
	scale := 4
	share := py2v_true_div1(1, scale)
	inverse_rate := py2v_float_pow1(rate, -1)
	doubled := py2v_integer_power1(2, one, 'module_constant_initializer_refusals.py:39')
	dashes := '-'.repeat(one)
	println('start')
	late := 3
	lates := [late, 4]
	bump()
	firsts << 5
	println('${shifted(2)} ${Range.low} ${red} ${level} ${alias}')
	show()
}
