module main

import math
import arrays
import strconv

fn grow(mut values []int) {
	values << 9
}

fn show() {
	println('${py2v_float_text1(inverse)} ${py2v_float_text1(half)} ${letter} ${largest} ${mixed}')
	println('${grown} ${@shared} ${handed} ${late}')
	println(root.str() + ' ' + (if ('e' in vowels) { 'True' } else { 'False' }).str() + ' ' + quotes.str() + ' ' + listed.str() + ' ' + bar.str() + ' ' + wide.str() + ' ' + edge.str() + ' ' + edge_name.str())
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

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
}

fn py2v_sum_float_suffix1(items []f64, start f64) f64 {
	mut total := start
	for item in items { total += item }
	return total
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
	base := 2
	numbers := [4, 1, 3]
	inverse := py2v_float_pow1(f64(base), f64(-1))
	half := py2v_true_div1(f64(numbers.len), base)
	letter := rune(base + 63)
	largest := arrays.max(numbers) or { panic('!') }
	mixed := py2v_sum_float_suffix1([f64(1.5), f64(2)], f64(0))
	mut grown := numbers.sorted()
	@shared := numbers.sorted()
	mut handed := numbers.sorted()
	root := py2v_float_pow1(-8, f64(base) / 3)
	vowels := py2v_distinct1('aeiou'.split(''))
	quotes := [rune(39), rune(34)]
	listed := numbers.str()
	bar := '='.repeat(numbers.len)
	huge := 1e+20
	wide := int(huge)
	edge := math.abs(i64(-9223372036854775808))
	small := -7
	edge_name := math.abs(small)
	println('start')
	late := py2v_integer_mul1(numbers.len, 2, 'module_constant_call_refusals.py:27', 'multiplication')
	grown << 5
	alias := @shared
	println(alias)
	grow(mut handed)
	show()
}
