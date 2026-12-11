module main

import math
import arrays

fn weighted(digits []int) int {
	return py2v_integer_inferred_sum1(py2v_range_array1(0, py2v_range_bound1(digits.len), 1).map(py2v_integer_power1(digits[it], int(it + 1), 'comp_target_enumerate.py:4')), 0, 'comp_target_enumerate.py:4')
}

fn shifted(xs []int) []int {
	return py2v_range_array1(0, py2v_range_bound1(xs.len), 1).filter((math.modulo_floored[int](int(it + 2), 2) == 0 || xs[it] > 3)).map(py2v_integer_power1(xs[it], int(it + 2), 'comp_target_enumerate.py:8'))
}

@[inline]
fn py2v_range_bound1[T](value T) int {
	$if T is $int || T is bool {
		return int(value)
	} $else $if T is $sumtype {
		$for variant in T.variants {
			$if variant is $int || variant is bool {
				if value is variant {
					return int(value)
				}
			}
		}
		panic('TypeError: range needs integer bounds')
	} $else {
		$compile_error('py2v_unsupported_range_bound: range needs integer bounds')
	}
}

fn py2v_range_array1(start int, stop int, step int) []int {
	if step == 0 {
		panic('ValueError: range() arg 3 must not be zero')
	}
	mut values := []int{}
	for current := start; if step > 0 { current < stop } else { current > stop }; current += step {
		values << current
		if step > 0 {
			if u64(step) >= u64(stop) - u64(current) { break }
		} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
			break
		}
	}
	return values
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

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn py2v_integer_sum1[T](items []T, start int, site string) int {
	$if (T is $int && T !is u64) || T is bool {
		mut total := start
		for item in items { total = py2v_integer_add1(total, int(item), site, 'sum') }
		return total
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn py2v_integer_inferred_sum1[T](items []T, start int, site string) T {
	$if T is u64 {
		$compile_error('py2v_unsupported_wide_integer: sum may exceed u64')
	} $else $if T is $int {
		value := py2v_integer_sum1(items, start, site)
		if value < int(math.minof[T]()) || value > int(math.maxof[T]()) {
			py2v_integer_overflow1(site, 'integer narrowing')
		}
		return T(value)
	} $else $if T is $float {
		$compile_error('py2v_unsupported_unproven_float_sum: Python element types are not proven')
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn py2v_int_tuple_text1[T](values T) string {
	mut items := []string{cap: values.len}
	for value in values {
		items << value.str()
	}
	trailing := if values.len == 1 { ',' } else { '' }
	return '(' + items.join(', ') + trailing + ')'
}

fn main() {
	println(weighted([8, 9]))
	println(weighted([]))
	println(shifted([1, 5, 2, 7]))
	i := 99
	values := [2, 3, 5]
	println(py2v_range_array1(0, py2v_range_bound1(values.len), 1).map(py2v_integer_power1(values[it], it, 'comp_target_enumerate.py:17')))
	println(py2v_range_array1(0, py2v_range_bound1(values.len), 1).map(py2v_integer_power1(values[it], int(it + 1), 'comp_target_enumerate.py:18')))
	println((arrays.min(py2v_range_array1(0, py2v_range_bound1(values.len), 1).map(int(py2v_integer_power1(values[it], it, 'comp_target_enumerate.py:19')) - it)) or { panic('!') }).str() + ' ' + (arrays.max(py2v_range_array1(0, py2v_range_bound1(values.len), 1).map(py2v_integer_power1(values[it], it, 'comp_target_enumerate.py:19'))) or { panic('!') }).str())
	println((if py2v_range_array1(0, py2v_range_bound1(values.len), 1).map(py2v_integer_power1(values[it], it, 'comp_target_enumerate.py:20') > 20).any(it) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_range_array1(0, py2v_range_bound1(values.len), 1).map(py2v_integer_power1(values[it], it, 'comp_target_enumerate.py:20') > 1).all(it) {
		'True'
	} else {
		'False'
	}).str())
	println(py2v_range_array1(0, py2v_range_bound1(values.len), 1).map((py2v_integer_power1(values[it], it, 'comp_target_enumerate.py:21')).str()).join('-'))
	println([
		(py2v_range_array1(0, py2v_range_bound1(values.len), 1).map(py2v_integer_power1(values[it], it, 'comp_target_enumerate.py:22')).clone()).str(),
		(py2v_int_tuple_text1(py2v_range_array1(0, py2v_range_bound1(values.len), 1).map(py2v_integer_mul1(values[it], it, 'comp_target_enumerate.py:22', 'multiplication')))).str(),
	].join(' '))
	println(i)
}
