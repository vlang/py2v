module main

import math
import arrays

fn indexed(xs []int) []int {
	mut py2v_comp1 := []int{}
	for i, v_ in xs {
		py2v_comp1 << py2v_integer_mul1(i, v_, 'comp_multi_for_tuple.py:2', 'multiplication')
	}
	return py2v_comp1
}

fn odd_positions(xs []string) []string {
	mut py2v_comp2 := []string{}
	for i, v_ in xs {
		if math.modulo_floored[int](i, 2) == 1 {
			py2v_comp2 << v_
		}
	}
	return py2v_comp2
}

fn zipped(a []int, b []int) []int {
	mut py2v_comp3 := []int{}
	py2v_zip_first1 := a
	py2v_zip_second2 := b
	py2v_zip_len3 := if py2v_zip_first1.len < py2v_zip_second2.len {
		py2v_zip_first1.len
	} else {
		py2v_zip_second2.len
	}
	for py2v_zip_index4 in 0 .. py2v_zip_len3 {
		x := py2v_zip_first1[py2v_zip_index4]
		y := py2v_zip_second2[py2v_zip_index4]
		py2v_comp3 << x + y
	}
	return py2v_comp3
}

fn items(d map[string]int) []string {
	mut py2v_comp4 := []string{}
	for k, v_ in d {
		if v_ > 1 {
			py2v_comp4 << k + v_.str()
		}
	}
	return py2v_comp4
}

fn average_mode(xs []int) {
	mut result := []int{}
	for x in xs {
		result << xs.count(it == x)
	}
	y := arrays.max(result) or { panic('!') }
	mut py2v_comp5 := []int{}
	for i, value in result {
		if value == y {
			py2v_comp5 << xs[i]
		}
	}
	println('${py2v_distinct1(py2v_comp5).sorted()}')
}

fn mixed(xs []int, t []int) []int {
	mut py2v_comp6 := []int{}
	for i, v_ in xs {
		for w in t {
			py2v_comp6 << int(i + v_) + w
		}
	}
	return py2v_comp6
}

fn zipped_set(a []int, b []int) {
	mut py2v_comp7 := []int{}
	py2v_zip_first5 := a
	py2v_zip_second6 := b
	py2v_zip_len7 := if py2v_zip_first5.len < py2v_zip_second6.len {
		py2v_zip_first5.len
	} else {
		py2v_zip_second6.len
	}
	for py2v_zip_index8 in 0 .. py2v_zip_len7 {
		x := py2v_zip_first5[py2v_zip_index8]
		y := py2v_zip_second6[py2v_zip_index8]
		py2v_comp7 << py2v_integer_mul1(x, y, 'comp_multi_for_tuple.py:30', 'multiplication')
	}
	println('${py2v_distinct1(py2v_comp7).sorted()}')
}

fn keys_set(d map[string]int) {
	mut py2v_comp8 := []string{}
	for k, v_ in d {
		if v_ > 1 {
			py2v_comp8 << k
		}
	}
	println('${py2v_distinct1(py2v_comp8).sorted()}')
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

fn main() {
	zipped_set([1, 2, 3], [3, 2, 1])
	keys_set(map[string]int{
		'a': 1
		'b': 2
		'c': 3
	})
	println(indexed([5, 6, 7]))
	println(odd_positions(['a', 'b', 'c', 'd']))
	println(zipped([1, 2, 3], [10, 20, 30]))
	println(items(map[string]int{
		'a': 1
		'b': 2
		'c': 3
	}))
	average_mode([1, 2, 2, 3, 3])
	println(mixed([5, 6], [1, 2]))
}
