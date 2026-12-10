module main

import math

pub struct Watch {
}

fn (self Watch) note(value int) int {
	println('note ${value}')
	return value
}

fn g(a int, b int) int {
	println('g ${a} ${b}')
	return a + b
}

fn main_func() {
	xs := [1, 2]
	ys := [0, 1]
	println((fn [ys] (py2v_comp_values2 []int) []int {
		mut py2v_comp_output3 := []int{}
		for py2v_comp_item1 in py2v_comp_values2 {
			if !((fn [py2v_comp_item1] (py2v_comp_values5 []int) bool {
				for py2v_comp_item4 in py2v_comp_values5 {
					if !(g(py2v_comp_item1, py2v_comp_item4) > 0) { return false }
				}
				return true
			})(ys)) {
				continue
			}
			py2v_comp_output3 << py2v_integer_inferred_sum1(ys.map(g(py2v_comp_item1, it)), 0, 'nested_comprehension_effects.py:10')
		}
		return py2v_comp_output3
	})(xs))
	println(xs.filter(fn [ys] (py2v_comp_item6 int) bool {
		return (fn [py2v_comp_item6] (py2v_comp_values8 []int) bool {
			for py2v_comp_item7 in py2v_comp_values8 {
				if g(py2v_comp_item6, py2v_comp_item7) > 2 { return true }
			}
			return false
		})(ys)
	}))
	println(xs.filter(fn (py2v_comp_item9 int) bool {
		return (fn [py2v_comp_item9] (py2v_comp_values11 []int) bool {
			for py2v_comp_item10 in py2v_comp_values11 {
				if !(py2v_comp_item10 < 2) { continue }
				if g(py2v_comp_item9, py2v_comp_item10) > 0 { return true }
			}
			return false
		})([]int{len: 3, init: index})
	}))
	println(xs.map(fn (py2v_comp_item12 int) int {
		return int((fn [py2v_comp_item12] (py2v_comp_values14 []int) bool {
			for py2v_comp_item13 in py2v_comp_values14 {
				if !(g(py2v_comp_item12, py2v_comp_item13) < 2) { return false }
			}
			return true
		})([]int{len: 3, init: index}))
	}))
	println(xs.map(fn (py2v_comp_item15 int) int {
		return int((fn [py2v_comp_item15] (py2v_comp_values17 []int) bool {
			for py2v_comp_item16 in py2v_comp_values17 {
				if py2v_comp_item15 == py2v_comp_item16 || py2v_integer_floor_div1(12, py2v_comp_item16 - 2, 'nested_comprehension_effects.py:14') > 0 {
					return true
				}
			}
			return false
		})([py2v_comp_item15, 2]))
	}))
}

fn watch() {
	w := Watch{}
	println((fn [w] (py2v_comp_values19 []int) []int {
		mut py2v_comp_output20 := []int{}
		for py2v_comp_item18 in py2v_comp_values19 {
			if !(py2v_integer_inferred_sum1([10].map(w.note(py2v_comp_item18 + it)), 0, 'nested_comprehension_effects.py:25') > 0) {
				continue
			}
			py2v_comp_output20 << w.note(py2v_comp_item18)
		}
		return py2v_comp_output20
	})([1, 2]))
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

@[inline]
fn py2v_integer_floor_div1(a int, b int, _ string) int {
	if b == 0 { panic('ZeroDivisionError: integer division or modulo by zero') }
	r := a % b
	adjust := r != 0 && (r < 0) != (b < 0)
	return a / b - int(adjust)
}

fn main() {
	main_func()
	watch()
}
