module main

import math
import pyrt

fn take(items []int) []int {
	return items
}

fn squares(rows []int) [][]int {
	return rows.map(fn (py2v_comp_item18 int) []int {
		return take([]int{len: 3, init: index}.map(py2v_integer_mul1(py2v_comp_item18, it, 'nested_comprehension_values.py:20', 'multiplication')))
	})
}

fn row_totals(rows []map[string]int) []int {
	return rows.map(fn (py2v_comp_item19 map[string]int) int {
		return py2v_integer_inferred_sum1((fn [py2v_comp_item19] (py2v_comp_map20 map[string]int) []i64 {
			mut py2v_comp_result21 := []i64{}
			for py2v_comp_key22, py2v_comp_value23 in py2v_comp_map20 {
				if !(py2v_comp_key22 != '') { continue }
				py2v_comp_result21 << py2v_comp_value23 + py2v_comp_item19.len
			}
			return py2v_comp_result21
		})(py2v_comp_item19), 0, 'nested_comprehension_values.py:24')
	})
}

fn scaling(py2v_factor_in24 f64) [][]f64 {
	mut factor := py2v_factor_in24
	factor = f64(factor)
	return []int{len: 2, init: index}.map(fn [factor] (py2v_comp_item25 int) []f64 {
		return []int{len: 2, init: index}.map(factor * int(it == py2v_comp_item25))
	})
}

fn main_func() {
	grid := [squares([1, 2]), squares([3])]
	assert grid[0][1] == [0, 2, 4]
	println(grid)
	println(row_totals([{
		'one': 1
	}, {
		'a': 1
		'b': 2
		'':  10
	}]))
	println(scaling(5))
	println([]int{len: 3, init: index}.map(fn (py2v_comp_item26 int) int {
		return 1 + py2v_integer_inferred_sum1([]int{len: 3, init: index}.map(py2v_integer_mul1(py2v_comp_item26, it, 'nested_comprehension_values.py:38', 'multiplication')), 0, 'nested_comprehension_values.py:38')
	}))
	println([]int{len: 3, init: index}.map(fn (py2v_comp_item27 int) f64 {
		return 1.0 + py2v_float_sum1([]int{len: 3, init: index}.map(f64(py2v_integer_mul1(py2v_comp_item27, it, 'nested_comprehension_values.py:39', 'multiplication')) / 2), 0.0, true)
	}))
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

fn py2v_native_list_get1[T](items []T, i int) T {
	return items[if i < 0 { items.len + i } else { i }]
}

fn py2v_slice_step1[T](values []T, lower ?int, upper ?int, step int) []T {
	if step == 0 {
		panic('ValueError: slice step cannot be zero')
	}
	n := values.len
	min_index := if step < 0 { -1 } else { 0 }
	max_index := if step < 0 { n - 1 } else { n }
	mut start := if step < 0 { max_index } else { min_index }
	mut stop := if step < 0 { min_index } else { max_index }
	if bound := lower {
		offset := if bound < 0 { bound + n } else { bound }
		start = if offset < min_index {
			min_index
		} else if offset > max_index {
			max_index
		} else {
			offset
		}
	}
	if bound := upper {
		offset := if bound < 0 { bound + n } else { bound }
		stop = if offset < min_index {
			min_index
		} else if offset > max_index {
			max_index
		} else {
			offset
		}
	}
	mut result := []T{}
	for index := start; if step < 0 { index > stop } else { index < stop }; index += step {
		result << values[index]
		if (step < 0 && step <= stop - index) || (step > 0 && step >= stop - index) {
			break
		}
	}
	return result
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

fn py2v_float_sum1(values []f64, start f64, integer_start bool) f64 {
	mut total := start
	mut correction := 0.0
	mut first := 0
	if integer_start && values.len > 0 {
		total += values[0]
		first = 1
	}
	for value in values[first..] {
		next := total + value
		correction += if math.abs(total) >= math.abs(value) {
			(total - next) + value
		} else {
			(value - next) + total
		}
		total = next
	}
	return if correction != 0.0 && !math.is_inf(correction, 0) && !math.is_nan(correction) {
		total + correction
	} else {
		total
	}
}

fn main() {
	println([]int{len: 3, init: index}.map(fn (py2v_comp_item1 int) map[int]int {
		return (fn [py2v_comp_item1] (py2v_comp_values3 []int) map[int]int {
			mut py2v_comp_output4 := map[int]int{}
			for py2v_comp_item2 in py2v_comp_values3 {
				py2v_comp_key5 := py2v_comp_item2
				py2v_comp_output4[py2v_comp_key5] = py2v_comp_item1 + py2v_comp_item2
			}
			return py2v_comp_output4
		})([]int{len: 2, init: index})
	}))
	println((fn (py2v_comp_values7 []int) map[int]int {
		mut py2v_comp_output8 := map[int]int{}
		for py2v_comp_item6 in py2v_comp_values7 {
			py2v_comp_key9 := py2v_comp_item6
			py2v_comp_output8[py2v_comp_key9] = py2v_integer_inferred_sum1([1, 2].map(py2v_comp_item6 + it), 0, 'nested_comprehension_values.py:2')
		}
		return py2v_comp_output8
	})([1, 2]).len)
	println([1, 2].map(fn (py2v_comp_item10 int) [][]int {
		return [1, 2].map([py2v_comp_item10, it])
	}).len)
	println([[1, 2], [3, 4]].map(fn (py2v_comp_item11 []int) []int {
		return [-1, 0].map(py2v_native_list_get1[int](py2v_comp_item11, it))
	}))
	println([[1, 2], [3, 4]].map(fn (py2v_comp_item12 []int) []int {
		return [0, 1].map(py2v_native_list_get1[int](py2v_comp_item12, it - 1))
	}))
	println([[1, 2], [3, 4]].map(fn (py2v_comp_item13 []int) [][]int {
		return [-1, 10].map(py2v_slice_step1(py2v_comp_item13, ?int(none), it, 1))
	}))
	flags := ['a', 'bb'].map(fn (py2v_comp_item14 string) []bool {
		return [1, 2].map(py2v_comp_item14.len_utf8() == it)
	})
	println(pyrt.str(pyrt.box(flags)))
	assert flags[0][0]
	println(pyrt.str(pyrt.box(['a', 'bb'].map(fn (py2v_comp_item15 string) []bool {
		return [1, 2].map(py2v_comp_item15.len_utf8() == it)
	}))))
	assert []int{len: 3, init: index}.map(fn (py2v_comp_item16 int) bool {
		return []int{len: 3, init: index}.map(py2v_integer_mul1(py2v_comp_item16, it, 'nested_comprehension_values.py:11', 'multiplication')) == [
			0,
			2,
			4,
		]
	}) == [false, false, true]
	assert []int{len: 3, init: index}.map(fn (py2v_comp_item17 int) bool {
		return 4 in py2v_distinct1([]int{len: 3, init: index}.map(py2v_integer_mul1(py2v_comp_item17, it, 'nested_comprehension_values.py:12', 'multiplication')))
	}) == [false, false, true]
	main_func()
}
