module main

import pyrt
import math

const grid_rows = 2

pub struct Grid {
pub mut:
	n     int
	cells &pyrt.ListRef[&pyrt.ListRef[int]] = &pyrt.ListRef[&pyrt.ListRef[int]]{}
}

fn (mut self Grid) init(n int) {
	self.n = n
	self.cells = pyrt.list_ref[&pyrt.ListRef[int]](py2v_range_array1(0, py2v_range_bound1(grid_rows), 1).map(pyrt.list_ref[int]([0].repeat(n))))
}

fn (mut self Grid) fill() int {
	py2v_range_stop1 := int(grid_rows)
	for r in int(0) .. py2v_range_stop1 {
		py2v_range_stop2 := int(self.n)
		for c in int(0) .. py2v_range_stop2 {
			self.cells.items[r].items[c] = int(py2v_integer_mul1(r, self.n, 'field_names_grid.py:11', 'multiplication')) + c
		}
	}
	return py2v_integer_inferred_sum1(self.cells.items.map(py2v_integer_sum1(it.items, 0, 'field_names_grid.py:12')), 0, 'field_names_grid.py:12')
}

pub fn py2v_new_grid(n int) Grid {
	mut py2v_instance := Grid{}
	py2v_instance.init(n)
	return py2v_instance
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
	mut g := py2v_new_grid(3)
	println('${g.fill()} ${g.n} ${g.n} ${grid_rows}')
	println((pyrt.str(pyrt.box(g.cells))).str() + ' ' + (if (typeof(g.cells).name != '') {
		'True'
	} else {
		'False'
	}).str())
}
