module main

import math

const grid_rows = 2
const grid_limits = [1, 5]
const grid_name = 'grid'

pub struct Grid {
pub mut:
	n         int
	cells     []int
	row_count int
}

fn (mut self Grid) init(n int) {
	self.n = n
	self.cells = [0].repeat(n)
	self.row_count = grid_rows + grid_rows
}

fn (mut self Grid) total() int {
	py2v_range_stop1 := int(self.n)
	for c in int(0) .. py2v_range_stop1 {
		self.cells[c] = py2v_integer_mul1(c, self.row_count, 'field_names_class_constants.py:13', 'multiplication')
	}
	return py2v_integer_inferred_sum1(self.cells, 0, 'field_names_class_constants.py:14') + grid_limits[1]
}

fn (self Grid) label() string {
	return grid_name + ([]int{len: 2, init: index}.map(grid_rows + it)).str()
}

pub fn py2v_new_grid(n int) Grid {
	mut py2v_instance := Grid{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Wide {
	Grid
pub mut:
	extra int
}

fn (mut self Wide) init(n int) {
	self.Grid.init(n)
	self.extra = grid_rows + 1
}

fn (self Wide) more() int {
	return py2v_integer_generic_mul1(grid_rows, self.n, 'field_names_class_constants.py:26', |py2v_operand2, py2v_operand3| py2v_operand2 * py2v_operand3)
}

pub fn py2v_new_wide(n int) Wide {
	mut py2v_instance := Wide{}
	py2v_instance.init(n)
	return py2v_instance
}

const shadow_size = 3

pub struct Shadow {
pub mut:
	size int = 3
}

fn (mut self Shadow) init() {
	self.size = 4
}

pub fn py2v_new_shadow() Shadow {
	mut py2v_instance := Shadow{}
	py2v_instance.init()
	return py2v_instance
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

fn py2v_integer_generic_mul1[A, B, R](a A, b B, site string, fallback fn (A, B) R) R {
	$if A is $int && B is $int && R is $int {
		$if A is u64 || B is u64 || R is u64 {
			$compile_error('py2v_unsupported_wide_integer: generic arithmetic needs a signed native result')
		} $else {
			value := py2v_integer_mul1(int(a), int(b), site, 'multiplication')
			if value < int(math.minof[R]()) || value > int(math.maxof[R]()) {
				py2v_integer_overflow1(site, 'integer narrowing')
			}
			return R(value)
		}
	} $else {
		return fallback(a, b)
	}
}

fn main() {
	mut g := py2v_new_grid(3)
	println('${g.total()} ${g.n} ${g.cells} ${g.row_count} ${grid_rows} ${g.label()}')
	mut w := py2v_new_wide(4)
	println('${w.more()} ${w.total()} ${w.extra} ${py2v_new_shadow().size} ${shadow_size}')
}
