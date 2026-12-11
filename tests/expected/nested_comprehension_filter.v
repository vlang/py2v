module main

import math
import arrays

fn primes(limit int) []int {
	return py2v_range_array1(py2v_range_bound1(2), py2v_range_bound1(limit), 1).filter(fn (py2v_comp_item16 int) bool {
		return (fn [py2v_comp_item16] (py2v_comp_values18 []int) bool {
			for py2v_comp_item17 in py2v_comp_values18 {
				if !(py2v_integer_mod1(py2v_comp_item16, py2v_comp_item17, 'nested_comprehension_filter.py:14') != 0) {
					return false
				}
			}
			return true
		})(py2v_range_array1(py2v_range_bound1(2), py2v_range_bound1(py2v_comp_item16), 1))
	}).map(it)
}

fn keep(xs []int, ys []int) []int {
	return xs.filter(fn [ys] (py2v_comp_item19 int) bool {
		return (fn [py2v_comp_item19] (py2v_comp_values21 []int) bool {
			for py2v_comp_item20 in py2v_comp_values21 {
				if !(py2v_comp_item19 != py2v_comp_item20) { return false }
			}
			return true
		})(ys) && py2v_comp_item19 > 1
	})
}

fn palindromes(words []string) []string {
	return words.filter(fn (py2v_comp_item22 string) bool {
		return (fn [py2v_comp_item22] (py2v_comp_values24 []int) bool {
			for py2v_comp_item23 in py2v_comp_values24 {
				if !((py2v_string_index1(py2v_comp_item22, py2v_comp_item23, none) or { panic(err) }) == (py2v_string_index1(py2v_comp_item22, py2v_comp_item22.len_utf8() - 1 - py2v_comp_item23, none) or { panic(err) })) {
					return false
				}
			}
			return true
		})(py2v_range_array1(0, py2v_range_bound1(py2v_comp_item22.len_utf8()), 1))
	})
}

fn main_func() {
	println(primes(30))
	println(keep([1, 2, 3, 4, 5], [2, 4]))
	println(palindromes(['apple', 'bob', 'kayak', 'zed']))
	println(py2v_distinct1([1, 2, 3, 4, 5].filter(fn (py2v_comp_item25 int) bool {
		return (fn [py2v_comp_item25] (py2v_comp_values27 []int) bool {
			for py2v_comp_item26 in py2v_comp_values27 {
				if py2v_comp_item25 == py2v_integer_mul1(2, py2v_comp_item26, 'nested_comprehension_filter.py:29', 'multiplication') {
					return true
				}
			}
			return false
		})([1, 2])
	}).map(math.modulo_floored[int](it, 3))).len)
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

fn py2v_string_index1(value string, index i64, index_error ?IError) !string {
	chars := value.runes()
	offset := if index < 0 { i64(chars.len) + index } else { index }
	if offset < 0 || offset >= i64(chars.len) {
		return index_error or { error('IndexError: string index out of range') }
	}
	return chars[int(offset)].str()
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
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
}

fn main() {
	numbers := []int{len: 20 - 2, init: index + 2}.filter(fn (py2v_comp_item1 int) bool {
		return (fn [py2v_comp_item1] (py2v_comp_values3 []int) bool {
			for py2v_comp_item2 in py2v_comp_values3 {
				if !(py2v_truth1(py2v_integer_mod1(py2v_comp_item1, py2v_comp_item2, 'nested_comprehension_filter.py:2'))) {
					return false
				}
			}
			return true
		})(py2v_range_array1(py2v_range_bound1(2), py2v_range_bound1(py2v_comp_item1), 1))
	}).map(it)
	println(numbers)
	wanted := [2, 5, 9]
	println([]int{len: 8 - 1, init: index + 1}.filter(fn [wanted] (py2v_comp_item4 int) bool {
		return (fn [py2v_comp_item4] (py2v_comp_values6 []int) bool {
			for py2v_comp_item5 in py2v_comp_values6 {
				if py2v_comp_item4 == py2v_comp_item5 { return true }
			}
			return false
		})(wanted)
	}).map(it))
	println([]int{len: 8 - 1, init: index + 1}.filter(fn [wanted] (py2v_comp_item7 int) bool {
		return !(fn [py2v_comp_item7] (py2v_comp_values9 []int) bool {
			for py2v_comp_item8 in py2v_comp_values9 {
				if py2v_comp_item7 == py2v_comp_item8 + 1 { return true }
			}
			return false
		})(wanted)
	}).map(it))
	println([3, 7, 11].filter(fn [wanted] (py2v_comp_item10 int) bool {
		return (arrays.min(wanted.map(math.abs(py2v_comp_item10 - it))) or { panic('!') }) < 2
	}))
	println([3, 7, 11].filter(fn [wanted] (py2v_comp_item11 int) bool {
		return (arrays.max(wanted.map(it - py2v_comp_item11)) or { panic('!') }) > 0
	}))
	println([3, 7, 11].filter(fn [wanted] (py2v_comp_item12 int) bool {
		return py2v_integer_inferred_sum1(wanted.filter(it < py2v_comp_item12), 0, 'nested_comprehension_filter.py:9') > 5
	}))
	println([1, 2, 3, 4, 5].count(fn [wanted] (py2v_comp_item13 int) bool {
		return (fn [py2v_comp_item13] (py2v_comp_values15 []int) bool {
			for py2v_comp_item14 in py2v_comp_values15 {
				if py2v_comp_item13 == py2v_comp_item14 { return true }
			}
			return false
		})(wanted)
	}))
	main_func()
}
