module main

import math
import arrays

fn readers(xs []int, ys []int) {
	mut py2v_comp1 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp1 << py2v_integer_mul1(a, b, 'comp_multi_for_item_readers.py:2', 'multiplication')
		}
	}
	println('${py2v_distinct1(py2v_comp1).sorted()}')
	mut py2v_comp2 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp2 << py2v_integer_mul1(a, b, 'comp_multi_for_item_readers.py:3', 'multiplication')
		}
	}
	println(py2v_distinct1(py2v_comp2).len)
	mut py2v_comp3 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp3 << py2v_integer_mul1(a, b, 'comp_multi_for_item_readers.py:4', 'multiplication')
		}
	}
	println(py2v_integer_inferred_sum1(py2v_distinct1(py2v_comp3), 0, 'comp_multi_for_item_readers.py:4'))
	mut py2v_comp4 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp4 << py2v_integer_mul1(a, b, 'comp_multi_for_item_readers.py:5', 'multiplication')
		}
	}
	println(arrays.min(py2v_distinct1(py2v_comp4)) or { panic('!') })
	mut py2v_comp5 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp5 << py2v_integer_mul1(a, b, 'comp_multi_for_item_readers.py:6', 'multiplication')
		}
	}
	println(arrays.max(py2v_distinct1(py2v_comp5)) or { panic('!') })
	mut py2v_comp6 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp6 << a - b
		}
	}
	println(if py2v_distinct1(py2v_comp6).any(py2v_truth1(it)) { 'True' } else { 'False' })
	mut py2v_comp7 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp7 << a - b
		}
	}
	println(if py2v_distinct1(py2v_comp7).all(py2v_truth1(it)) { 'True' } else { 'False' })
	mut py2v_comp8 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp8 << py2v_integer_mul1(a, b, 'comp_multi_for_item_readers.py:9', 'multiplication')
		}
	}
	println(if (4 in py2v_distinct1(py2v_comp8)) { 'True' } else { 'False' })
	mut py2v_comp9 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp9 << py2v_integer_mul1(a, b, 'comp_multi_for_item_readers.py:10', 'multiplication')
		}
	}
	println(if (5 !in py2v_distinct1(py2v_comp9)) { 'True' } else { 'False' })
}

fn words(heads []string, tails []string) int {
	mut py2v_comp10 := []string{}
	for h in heads {
		for t in tails {
			py2v_comp10 << h + t
		}
	}
	seen := py2v_distinct1(py2v_comp10)
	if ('ay' in seen) {
		println(if ('zz' !in seen) { 'True' } else { 'False' })
	}
	println((arrays.min(seen) or { panic('!') }).str() + ' ' + (arrays.max(seen) or { panic('!') }).str())
	mut py2v_comp11 := []string{}
	for h in heads {
		for t in tails {
			py2v_comp11 << h + t
		}
	}
	println('${py2v_distinct1(py2v_comp11).sorted()}')
	return seen.len
}

fn scaled(xs []f64, ks []f64) {
	mut py2v_comp12 := []f64{}
	for x in xs {
		for k in ks {
			py2v_comp12 << x * k
		}
	}
	println('${py2v_distinct1(py2v_comp12).sorted()}')
	mut py2v_comp13 := []f64{}
	for x in xs {
		for k in ks {
			py2v_comp13 << x * k
		}
	}
	println(py2v_distinct1(py2v_comp13).len)
}

fn positions(xs []int) string {
	mut py2v_comp14 := []int{}
	for i, v_ in xs {
		if v_ > 1 {
			py2v_comp14 << i
		}
	}
	return '${py2v_distinct1(py2v_comp14).len} of ${xs.len}'
}

fn main_func() {
	readers([3, 2, 1], [1, 2])
	println(words(['b', 'a'], ['y', 'x']))
	scaled([1.5, 0.5], [1.0, 3.0])
	println(positions([1, 2, 3, 2]))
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

fn py2v_distinct1[T](a []T) []T {
	mut b := []T{cap: a.len}
	for v in a {
		if v !in b {
			b << v
		}
	}
	return b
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

fn main() {
	main_func()
}
