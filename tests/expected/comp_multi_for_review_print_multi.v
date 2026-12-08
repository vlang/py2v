module main

import math

fn show(xs []int) {
	println(('${py2v_distinct1(xs).sorted()}').str() + ' ' + (py2v_integer_inferred_sum1(py2v_distinct1(xs).sorted(), 0, 'comp_multi_for_review_print_multi.py:2')).str())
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
	show([3, 1, 2, 1])
}
