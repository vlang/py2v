module main

import math
import arrays

fn primes_below(n int) []int {
	return [2] + py2v_range_array1(py2v_range_bound1(3), py2v_range_bound1(n), py2v_range_bound1(2)).filter(fn (py2v_comp_item1 int) bool {
		return (fn [py2v_comp_item1] (py2v_comp_values3 []int) bool {
			for py2v_comp_item2 in py2v_comp_values3 {
				if !(py2v_truth1(py2v_integer_mod1(py2v_comp_item1, py2v_comp_item2, 'list_concat_nested_comprehension.py:6'))) {
					return false
				}
			}
			return true
		})(py2v_range_array1(py2v_range_bound1(3), py2v_range_bound1(py2v_comp_item1), py2v_range_bound1(2)))
	}).map(it)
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

@[inline]
fn py2v_integer_mod1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer modulo by zero') }
	if b == -1 { return 0 }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return if adjust { r + b } else { r }
}

fn py2v_truth1[T](value T) bool {
	$if T is bool {
		return value
	} $else $if T is rune {
		return true
	} $else $if T is $int || T is $float {
		return value != 0
	} $else $if T is string || T is $array || T is $map {
		return value.len > 0
	} $else {
		$compile_error('py2v_unsupported_truth_value: all() and any() need bool, number, str, list or dict elements')
	}
}

@[noreturn]
fn py2v_integer_overflow1(site string, operation string) {
	flush_stdout()
	eprintln('py2v_integer_overflow: ${site}: ${operation} exceeds the V int range')
	exit(1)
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

fn main() {
	println(primes_below(20))
	evens := [2, 4]
	println(arrays.flatten([evens, [py2v_integer_inferred_sum1(py2v_range_array1(py2v_range_bound1(3), py2v_range_bound1(20), py2v_range_bound1(2)).filter(fn (py2v_comp_item4 int) bool {
		return (fn [py2v_comp_item4] (py2v_comp_values6 []int) bool {
			for py2v_comp_item5 in py2v_comp_values6 {
				if !(py2v_truth1(py2v_integer_mod1(py2v_comp_item4, py2v_comp_item5, 'list_concat_nested_comprehension.py:11'))) {
					return false
				}
			}
			return true
		})(py2v_range_array1(py2v_range_bound1(3), py2v_range_bound1(py2v_comp_item4), py2v_range_bound1(2)))
	}).map(it), 0, 'list_concat_nested_comprehension.py:11')]].clone()))
}
