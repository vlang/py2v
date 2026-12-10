module main

import math
import arrays

fn identity(n int) [][]int {
	return py2v_range_array1(0, py2v_range_bound1(n), 1).map(fn [n] (py2v_comp_item27 int) []int {
		return py2v_range_array1(0, py2v_range_bound1(n), 1).map(int(py2v_comp_item27 == it))
	})
}

fn transpose(m [][]int) [][]int {
	return py2v_range_array1(0, py2v_range_bound1(m[0].len), 1).map(fn [m] (py2v_comp_item28 int) []int {
		return m.map(it[py2v_comp_item28])
	})
}

fn multiply(a [][]int, b [][]int) [][]int {
	return py2v_range_array1(0, py2v_range_bound1(a.len), 1).map(fn [b, a] (py2v_comp_item29 int) []int {
		return py2v_range_array1(0, py2v_range_bound1(b[0].len), 1).map(fn [b, a, py2v_comp_item29] (py2v_comp_item30 int) int {
			return py2v_integer_inferred_sum1(py2v_range_array1(0, py2v_range_bound1(b.len), 1).map(py2v_integer_mul1(py2v_native_list_get1[int](py2v_native_list_get1[[]int](a, py2v_comp_item29), it), py2v_native_list_get1[int](py2v_native_list_get1[[]int](b, it), py2v_comp_item30), 'nested_comprehension_element.py:31', 'multiplication')), 0, 'nested_comprehension_element.py:31')
		})
	})
}

fn shares(xs []int, ys []int) []f64 {
	return xs.map(fn [ys] (py2v_comp_item31 int) f64 {
		return py2v_true_div1(py2v_comp_item31, f64(1 + ys.filter(it > py2v_comp_item31).len))
	})
}

fn halves(xs []int) [][]f64 {
	return xs.map(fn (py2v_comp_item32 int) []f64 {
		return []int{len: 3 - 1, init: index + 1}.map(py2v_true_div1(py2v_comp_item32, it))
	})
}

fn main_func() {
	println(identity(3))
	println(transpose([[1, 2, 3], [4, 5, 6]]))
	println(multiply([[1, 2], [3, 4]], [[1, 2], [3, 4]]))
	println(shares([1, 4, 9], [2, 5, 9]))
	println(halves([1, 3]))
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
fn py2v_integer_mod1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer modulo by zero') }
	if b == -1 { return 0 }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return if adjust { r + b } else { r }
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

fn py2v_string_index1(value string, index i64, index_error ?IError) !string {
	chars := value.runes()
	offset := if index < 0 { i64(chars.len) + index } else { index }
	if offset < 0 || offset >= i64(chars.len) {
		return index_error or { error('IndexError: string index out of range') }
	}
	return chars[int(offset)].str()
}

fn py2v_native_list_get1[T](items []T, i int) T {
	return items[if i < 0 { items.len + i } else { i }]
}

fn py2v_true_div1(a f64, b f64) f64 {
	if b == 0 {
		panic('division by zero')
	}
	return a / b
}

fn main() {
	xs := [1, 2, 3]
	ys := [2, 5, 9]
	println(xs.map(fn (py2v_comp_item1 int) int {
		return py2v_integer_inferred_sum1([]int{len: 4, init: index}.map(py2v_integer_mul1(py2v_comp_item1, it, 'nested_comprehension_element.py:4', 'multiplication')), 0, 'nested_comprehension_element.py:4')
	}))
	println(xs.map(fn [ys] (py2v_comp_item2 int) int {
		return arrays.min(ys.map(math.abs(py2v_comp_item2 - it))) or { panic('!') }
	}))
	println(xs.map(fn [ys] (py2v_comp_item3 int) int {
		return arrays.max(ys.map(py2v_integer_mul1(py2v_comp_item3, it, 'nested_comprehension_element.py:6', 'multiplication'))) or { panic('!') }
	}))
	println(xs.map(fn [ys] (py2v_comp_item4 int) int {
		return int((fn [py2v_comp_item4] (py2v_comp_values6 []int) bool {
			for py2v_comp_item5 in py2v_comp_values6 {
				if !(py2v_comp_item4 < py2v_comp_item5) { return false }
			}
			return true
		})(ys))
	}))
	println(if xs.map(fn [ys] (py2v_comp_item7 int) bool {
		return (fn [py2v_comp_item7] (py2v_comp_values9 []int) bool {
			for py2v_comp_item8 in py2v_comp_values9 {
				if py2v_integer_mul1(py2v_comp_item7, 3, 'nested_comprehension_element.py:8', 'multiplication') > py2v_comp_item8 {
					return true
				}
			}
			return false
		})(ys)
	}) == [true, true, true] {
		'True'
	} else {
		'False'
	})
	println(xs.map(fn (py2v_comp_item10 int) []int {
		return []int{len: 3, init: index}.map(py2v_integer_mul1(py2v_comp_item10, it, 'nested_comprehension_element.py:9', 'multiplication'))
	}))
	println([4, 6, 9].map(fn (py2v_comp_item11 int) int {
		return py2v_distinct1([]int{len: 6 - 1, init: index + 1}.map(py2v_integer_mod1(py2v_comp_item11, it, 'nested_comprehension_element.py:10'))).len
	}))
	println(xs.map(fn [ys] (py2v_comp_item12 int) string {
		return ys.map((py2v_comp_item12 + it).str()).join(',')
	}))
	println(xs.map(fn (py2v_comp_item13 int) []int {
		return py2v_range_array1(0, py2v_range_bound1(py2v_comp_item13), 1).map(py2v_integer_mul1(it, py2v_comp_item13, 'nested_comprehension_element.py:12', 'multiplication'))
	}))
	println(xs.map(fn (py2v_comp_item14 int) int {
		return py2v_integer_inferred_sum1(py2v_range_array1(0, py2v_range_bound1(py2v_comp_item14), 1).map(py2v_comp_item14 - it), 0, 'nested_comprehension_element.py:13')
	}))
	words := ['ab', 'cde', 'f']
	println(words.map(fn (py2v_comp_item15 string) []string {
		return py2v_comp_item15.split('').map(it + py2v_comp_item15)
	}))
	println(words.map(fn (py2v_comp_item16 string) int {
		return py2v_integer_inferred_sum1(py2v_comp_item16.split('').filter(it != (py2v_string_index1(py2v_comp_item16, 0, none) or { panic(err) })).map(1), 0, 'nested_comprehension_element.py:16')
	}))
	counts := {
		'a': 1
		'b': 5
	}
	println(xs.map(fn [counts] (py2v_comp_item17 int) int {
		return py2v_integer_inferred_sum1((fn [py2v_comp_item17] (py2v_comp_map18 map[string]int) []i64 {
			mut py2v_comp_result19 := []i64{}
			for py2v_comp_key20, py2v_comp_value21 in py2v_comp_map18 {
				py2v_comp_result19 << py2v_integer_mul1(py2v_comp_value21, py2v_comp_item17, 'nested_comprehension_element.py:18', 'multiplication')
			}
			return py2v_comp_result19
		})(counts), 0, 'nested_comprehension_element.py:18')
	}))
	println([0, 2].map(fn [counts] (py2v_comp_item22 int) []string {
		return (fn [py2v_comp_item22] (py2v_comp_map23 map[string]int) []string {
			mut py2v_comp_result24 := []string{}
			for py2v_comp_key25, py2v_comp_value26 in py2v_comp_map23 {
				if !(py2v_comp_value26 > py2v_comp_item22) { continue }
				py2v_comp_result24 << py2v_comp_key25
			}
			return py2v_comp_result24
		})(counts)
	}))
	main_func()
}
