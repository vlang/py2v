module main

import arrays
import math

fn trapped(heights []int) int {
	length := heights.len
	if length == 0 {
		return 0
	}
	mut left := [0].repeat(length)
	mut right := [0].repeat(length)
	left[0] = heights[0]
	py2v_range_stop1 := int(length)
	for k in int(1) .. py2v_range_stop1 {
		left[k] = arrays.max([heights[k], left[k - 1]]) or { panic('!') }
	}
	right[right.len - 1] = heights[heights.len - 1]
	py2v_range_start2 := int(length - 2)
	py2v_range_stop3 := int(-1)
	py2v_range_step4 := int(-1)
	if py2v_range_step4 == 0 { panic('ValueError: range() arg 3 must not be zero') }
	for k := py2v_range_start2; if py2v_range_step4 > 0 {
		k < py2v_range_stop3
	} else {
		k > py2v_range_stop3
	}; k = py2v_range_next1(k, py2v_range_stop3, py2v_range_step4) {
		right[k] = arrays.max([heights[k], right[k + 1]]) or { panic('!') }
	}
	mut py2v_comp1 := []int{}
	py2v_seq5 := arrays.group(left, right, heights)
	for py2v_item6 in py2v_seq5 {
		a := py2v_item6[0]
		b := py2v_item6[1]
		h := py2v_item6[2]
		py2v_comp1 << math.min(a, b) - h
	}
	return py2v_integer_sum1(py2v_comp1, 0, 'comp_target_zip.py:15')
}

fn py2v_range_next1(current int, stop int, step int) int {
	if step > 0 {
		if u64(step) >= u64(stop) - u64(current) {
			return stop
		}
	} else if u64(0) - u64(step) >= u64(current) - u64(stop) {
		return stop
	}
	return current + step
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
	println(trapped([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]))
	println(trapped([]))
	xs := [3, 1, 4, 1]
	ys := [1, 5]
	zs := [9, 2, 6]
	println(py2v_range_array1(0, py2v_range_bound1(arrays.min([xs.len, ys.len]) or { panic('!') }), 1).map(py2v_integer_power1(xs[it], ys[it], 'comp_target_zip.py:24')))
	println(py2v_range_array1(0, py2v_range_bound1(arrays.min([ys.len, xs.len]) or { panic('!') }), 1).map(py2v_integer_power1(ys[it], xs[it], 'comp_target_zip.py:25')))
	println(py2v_integer_inferred_sum1(py2v_range_array1(0, py2v_range_bound1(arrays.min([
		xs.len,
		ys.len,
		zs.len,
	]) or { panic('!') }), 1).map(py2v_integer_mul1(xs[it], int(py2v_integer_power1(ys[it], zs[it], 'comp_target_zip.py:26')), 'comp_target_zip.py:26', 'multiplication')), 0, 'comp_target_zip.py:26'))
	println(py2v_range_array1(0, py2v_range_bound1(arrays.min([zs.len, xs.len, ys.len]) or { panic('!') }), 1).filter(ys[it] > 1).map(ys[it] - int(py2v_integer_power1(zs[it], xs[it], 'comp_target_zip.py:27'))))
	println((arrays.min(py2v_range_array1(0, py2v_range_bound1(arrays.min([xs.len, zs.len]) or { panic('!') }), 1).map(py2v_integer_power1(xs[it], zs[it], 'comp_target_zip.py:28'))) or { panic('!') }).str() + ' ' + (arrays.max(py2v_range_array1(0, py2v_range_bound1(arrays.min([
		zs.len,
		xs.len,
	]) or { panic('!') }), 1).map(py2v_integer_power1(zs[it], xs[it], 'comp_target_zip.py:28'))) or { panic('!') }).str())
	println((if py2v_range_array1(0, py2v_range_bound1(arrays.min([xs.len, zs.len]) or { panic('!') }), 1).map(py2v_integer_power1(xs[it], zs[it], 'comp_target_zip.py:29') > 50).any(it) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if py2v_range_array1(0, py2v_range_bound1(arrays.min([xs.len, zs.len]) or { panic('!') }), 1).map(py2v_integer_power1(xs[it], zs[it], 'comp_target_zip.py:29') > 1).all(it) {
		'True'
	} else {
		'False'
	}).str())
	println(py2v_range_array1(0, py2v_range_bound1(arrays.min([xs.len, ys.len]) or { panic('!') }), 1).map((py2v_integer_power1(xs[it], ys[it], 'comp_target_zip.py:30')).str()).join(''))
}
