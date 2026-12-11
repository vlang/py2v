module main

import math
import arrays

fn show(d map[string]int) {
	mut py2v_comp1 := []string{}
	for k, v_ in d {
		py2v_comp1 << k + '=' + (py2v_integer_power1(v_, 2, 'comp_target_items.py:3')).str()
	}
	println(py2v_comp1)
	println(py2v_integer_inferred_sum1((fn (py2v_comp_map1 map[string]int) []i64 {
		mut py2v_comp_result2 := []i64{}
		for py2v_comp_key3, py2v_comp_value4 in py2v_comp_map1 {
			py2v_comp_result2 << py2v_integer_power1(py2v_comp_value4, py2v_comp_key3.len_utf8(), 'comp_target_items.py:4')
		}
		return py2v_comp_result2
	})(d), 0, 'comp_target_items.py:4'))
	mut py2v_comp2 := []int{}
	for k, v_ in d {
		py2v_comp2 << int(py2v_integer_power1(v_, 2, 'comp_target_items.py:5')) - k.len_utf8()
	}
	println(arrays.min(py2v_comp2) or { panic('!') })
	mut py2v_comp3 := []int{}
	for k, v_ in d {
		py2v_comp3 << py2v_integer_power1(v_, 2, 'comp_target_items.py:6')
	}
	println(arrays.max(py2v_comp3) or { panic('!') })
	mut py2v_comp4 := []bool{}
	for k, v_ in d {
		py2v_comp4 << py2v_integer_power1(v_, 2, 'comp_target_items.py:7') > 10
	}
	println((if py2v_comp4.any(it) { 'True' } else { 'False' }).str() + ' ' + (if (fn (py2v_comp_map5 map[string]int) []bool {
		mut py2v_comp_result6 := []bool{}
		for py2v_comp_key7, py2v_comp_value8 in py2v_comp_map5 {
			py2v_comp_result6 << py2v_integer_power1(py2v_comp_value8, 2, 'comp_target_items.py:7') > 10
		}
		return py2v_comp_result6
	})(d).all(it) {
		'True'
	} else {
		'False'
	}).str())
	mut py2v_comp5 := []string{}
	for k, v_ in d {
		py2v_comp5 << '${k}${py2v_integer_power1(v_, 2, 'comp_target_items.py:8')}'
	}
	println(py2v_comp5.join(''))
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

fn main() {
	prices := {
		'apple': 3
		'kiwi':  5
	}
	show(prices)
	println((fn (py2v_comp_map9 map[string]int) []string {
		mut py2v_comp_result10 := []string{}
		for py2v_comp_key11, py2v_comp_value12 in py2v_comp_map9 {
			if !(py2v_integer_power1(py2v_comp_value12, 2, 'comp_target_items.py:13') > 9) {
				continue
			}
			py2v_comp_result10 << py2v_comp_key11.repeat(py2v_comp_value12)
		}
		return py2v_comp_result10
	})(prices))
	println([(py2v_integer_inferred_sum1((fn (py2v_comp_map13 map[string]int) []i64 {
		mut py2v_comp_result14 := []i64{}
		for py2v_comp_key15, py2v_comp_value16 in py2v_comp_map13 {
			py2v_comp_result14 << py2v_integer_power1(py2v_comp_value16, 2, 'comp_target_items.py:14')
		}
		return py2v_comp_result14
	})(prices), 0, 'comp_target_items.py:14')).str(), (arrays.max((fn (py2v_comp_map17 map[string]int) []i64 {
		mut py2v_comp_result18 := []i64{}
		for py2v_comp_key19, py2v_comp_value20 in py2v_comp_map17 {
			py2v_comp_result18 << py2v_integer_power1(py2v_comp_value20, 2, 'comp_target_items.py:14')
		}
		return py2v_comp_result18
	})(prices)) or { panic('!') }).str()].join(' '))
	println([(if (fn (py2v_comp_map21 map[string]int) []bool {
		mut py2v_comp_result22 := []bool{}
		for py2v_comp_key23, py2v_comp_value24 in py2v_comp_map21 {
			py2v_comp_result22 << py2v_integer_power1(py2v_comp_value24, 2, 'comp_target_items.py:15') > 9
		}
		return py2v_comp_result22
	})(prices).any(it) {
		'True'
	} else {
		'False'
	}).str(), (if (fn (py2v_comp_map25 map[string]int) []bool {
		mut py2v_comp_result26 := []bool{}
		for py2v_comp_key27, py2v_comp_value28 in py2v_comp_map25 {
			py2v_comp_result26 << py2v_integer_power1(py2v_comp_value28, 2, 'comp_target_items.py:15') > 9
		}
		return py2v_comp_result26
	})(prices).all(it) {
		'True'
	} else {
		'False'
	}).str()].join(' '))
	println((fn (py2v_comp_map29 map[string]int) []string {
		mut py2v_comp_result30 := []string{}
		for py2v_comp_key31, py2v_comp_value32 in py2v_comp_map29 {
			py2v_comp_result30 << py2v_comp_key31.repeat(py2v_comp_value32)
		}
		return py2v_comp_result30
	})(prices).join(''))
}
