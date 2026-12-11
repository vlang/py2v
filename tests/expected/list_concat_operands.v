module main

import math
import arrays

fn coefficients(order int) []f64 {
	return arrays.append[f64]([1.0], [0.0].repeat(math.max(0, int(order))))
}

fn rotate(points []int, start int) []int {
	return arrays.append[int](points[start..], points[..start])
}

fn next_row(rows [][]int) []int {
	padded := arrays.append[int](arrays.append[int]([0], rows[rows.len - 1]), [0])
	return py2v_range_array1(0, py2v_range_bound1(padded.len - 1), 1).map(padded[it] + padded[it + 1])
}

fn evens(limit int) []int {
	return arrays.append[int]([2], py2v_range_array1(py2v_range_bound1(4), py2v_range_bound1(limit), py2v_range_bound1(2)).map(it))
}

fn left() []string {
	println('left')
	return ['l']
}

fn right() []string {
	println('right')
	return ['r']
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

fn main() {
	println(coefficients(3))
	println(arrays.flatten[int]([[0].repeat(3), [1].repeat(2)]))
	println(rotate([1, 2, 3, 4, 5], 2))
	println(next_row([[1], [1, 1]]))
	println(evens(11))
	squares := []int{len: 4, init: index}.map(py2v_integer_mul1(it, it, 'list_concat_operands.py:33', 'multiplication'))
	halves := []int{len: 3, init: index}.map(f64(it) / 2)
	println('${arrays.append[int](squares[1..], squares[..1])} ${arrays.append[f64](halves, [2.5])}')
	println(arrays.flatten[string]([arrays.flatten[string]([left(), right()]), left()]))
	words := ['b', 'a']
	loud := words.map(it.to_upper())
	println(arrays.append[string](loud, py2v_slice_step1(words, ?int(none), ?int(none), -1)))
	grid := [[1, 2], [3]]
	println(arrays.append[[]int](grid[1..], grid.map(it[..1])))
	empty := []int{}
	println('${arrays.append[int]([], squares)} ${arrays.append[int](squares, [])} ${arrays.append[int](empty, empty)} ${arrays.append[int](squares, squares)}')
}
