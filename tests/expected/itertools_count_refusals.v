module main

import arrays
import math
import strconv

fn float_start() f64 {
	for x in count(0.5) {
		if x > 2 {
			return x
		}
	}
	return 0.0
}

fn keyword_start() int {
	for n in count(3) {
		if n > 4 {
			return n
		}
	}
	return 0
}

fn zipped(words []string) int {
	mut total := 0
	py2v_zip_first1 := count(1)
	py2v_zip_second2 := words
	py2v_zip_len3 := if py2v_zip_first1.len < py2v_zip_second2.len {
		py2v_zip_first1.len
	} else {
		py2v_zip_second2.len
	}
	for py2v_zip_index4 in 0 .. py2v_zip_len3 {
		i := py2v_zip_first1[py2v_zip_index4]
		w := py2v_zip_second2[py2v_zip_index4]
		py2v_old5 := total
		py2v_aug_result10 := py2v_integer_generic_add1(py2v_old5, py2v_integer_generic_mul1(i, w.len_utf8(), 'itertools_count_refusals.py:25', |py2v_operand6, py2v_operand7| py2v_operand6 * py2v_operand7), 'itertools_count_refusals.py:25', |py2v_operand8, py2v_operand9| py2v_operand8 + py2v_operand9)
		total = py2v_aug_result10
	}
	return total
}

fn reassigned() int {
	for n in count(1) {
		mut py2v_iter_value11 := n
		py2v_iter_value11 = py2v_integer_generic_add1(py2v_iter_value11, 10, 'itertools_count_refusals.py:31', |py2v_operand12, py2v_operand13| py2v_operand12 + py2v_operand13)
		if py2v_iter_value11 > 12 {
			return py2v_iter_value11
		}
	}
	return 0
}

fn variable_step(step int) int {
	for n in count(0, step) {
		if n > 5 {
			return n
		}
	}
	return 0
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

fn py2v_integer_generic_mul1[A, B, R](a A, b B, site string, fallback fn (A, B) R) R {
	$if A is $int && B is $int && R is $int {
		$if A is u64 || B is u64 || R is u64 {
			$compile_error('py2v_unsupported_wide_integer: generic arithmetic needs a signed native result')
		} $else {
			value := py2v_integer_mul1(int(a), int(b), site, 'multiplication')
			if value < int(math.minof[R]()) || value > int(math.maxof[R]()) {
				py2v_integer_overflow1(site, 'integer narrowing')
			}
			return R(value)
		}
	} $else {
		return fallback(a, b)
	}
}

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn py2v_integer_generic_add1[A, B, R](a A, b B, site string, fallback fn (A, B) R) R {
	$if A is $int && B is $int && R is $int {
		$if A is u64 || B is u64 || R is u64 {
			$compile_error('py2v_unsupported_wide_integer: generic arithmetic needs a signed native result')
		} $else {
			value := py2v_integer_add1(int(a), int(b), site, 'addition')
			if value < int(math.minof[R]()) || value > int(math.maxof[R]()) {
				py2v_integer_overflow1(site, 'integer narrowing')
			}
			return R(value)
		}
	} $else {
		return fallback(a, b)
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
	println((py2v_float_text1(float_start())).str() + ' ' + (keyword_start()).str() + ' ' + (zipped([
		'a',
		'bb',
	])).str() + ' ' + (reassigned()).str() + ' ' + (variable_step(2)).str())
}
