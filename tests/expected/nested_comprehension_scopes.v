module main

import math
import arrays

pub struct Grid {
pub mut:
	n int
}

fn (mut self Grid) init(n int) {
	self.n = n
}

fn (self Grid) rows() [][]int {
	return py2v_range_array1(0, py2v_range_bound1(self.n), 1).map(fn [self] (py2v_comp_item41 int) []int {
		return py2v_range_array1(0, py2v_range_bound1(self.n), 1).map(int(py2v_integer_mul1(py2v_comp_item41, self.n, 'nested_comprehension_scopes.py:21', 'multiplication')) + it)
	})
}

pub fn py2v_new_grid(n int) Grid {
	mut py2v_instance := Grid{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Log {
pub mut:
	seen []int
}

fn (mut self Log) init() {
	self.seen = []int{}
}

fn (mut self Log) note(v_ int) int {
	self.seen << v_
	return v_
}

fn (mut self Log) small(xs []int) []int {
	return xs.filter(fn [mut self] (py2v_comp_item42 int) bool {
		return (fn [mut self, py2v_comp_item42] (py2v_comp_values44 []int) bool {
			for py2v_comp_item43 in py2v_comp_values44 {
				if !(self.note(int(py2v_integer_mul1(py2v_comp_item42, 10, 'nested_comprehension_scopes.py:33', 'multiplication')) + py2v_comp_item43) < 31) {
					return false
				}
			}
			return true
		})([]int{len: 2, init: index})
	})
}

pub fn py2v_new_log() Log {
	mut py2v_instance := Log{}
	py2v_instance.init()
	return py2v_instance
}

fn shifted(xs []int, k int) [][]int {
	base := 100
	return xs.map(fn [k, base] (py2v_comp_item45 int) []int {
		return py2v_range_array1(0, py2v_range_bound1(k), 1).map(int(base + int(py2v_integer_mul1(py2v_comp_item45, k, 'nested_comprehension_scopes.py:38', 'multiplication'))) + it)
	})
}

fn per_step(xs []int, ys []int) {
	for k in int(1) .. int(3) {
		println(xs.filter(fn [ys, k] (py2v_comp_item46 int) bool {
			return (fn [py2v_comp_item46, k] (py2v_comp_values48 []int) bool {
				for py2v_comp_item47 in py2v_comp_values48 {
					if py2v_integer_mul1(py2v_comp_item46, k, 'nested_comprehension_scopes.py:43', 'multiplication') == py2v_comp_item47 {
						return true
					}
				}
				return false
			})(ys)
		}))
	}
	mut step := 0
	for step < 2 {
		println(xs.map(fn [ys, step] (py2v_comp_item49 int) int {
			return py2v_integer_inferred_sum1(ys.map(int(py2v_integer_mul1(py2v_comp_item49, step, 'nested_comprehension_scopes.py:46', 'multiplication')) + it), 0, 'nested_comprehension_scopes.py:46')
		}))
		step = py2v_integer_add1(step, 1, 'nested_comprehension_scopes.py:47', 'addition')
	}
}

fn main_func() {
	per_step([1, 2, 3], [2, 4, 6])
	table := shifted([1, 2], 2)
	println(table.str() + ' ' + (if table == [[102, 103], [104, 105]] { 'True' } else { 'False' }).str() + ' ' + (table[1][0]).str() + ' ' + (table.len).str())
	store := [py2v_new_grid(3).rows(), table]
	println('${store[0][2]} ${store}')
	mut log := py2v_new_log()
	println('${log.small([1, 2, 3])} ${log.seen}')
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
	xs := [1, 2]
	ys := [0, 2]
	println(xs.map([]int{len: 3, init: index}.filter(fn [ys] (py2v_comp_item1 int) bool {
		return (fn [py2v_comp_item1] (py2v_comp_values3 []int) bool {
			for py2v_comp_item2 in py2v_comp_values3 {
				if py2v_comp_item1 == py2v_comp_item2 { return true }
			}
			return false
		})(ys)
	}).map(it)))
	println(xs.map(py2v_range_array1(0, py2v_range_bound1(it + 2), 1).filter(fn [ys] (py2v_comp_item4 int) bool {
		return (fn [py2v_comp_item4] (py2v_comp_values6 []int) bool {
			for py2v_comp_item5 in py2v_comp_values6 {
				if !(py2v_comp_item4 != py2v_comp_item5) { return false }
			}
			return true
		})(ys)
	}).map(it)))
	println([]int{len: 2, init: index}.map(fn (py2v_comp_item7 int) [][]int {
		return []int{len: 2, init: index}.map(fn [py2v_comp_item7] (py2v_comp_item8 int) []int {
			return []int{len: 2, init: index}.map(int(py2v_comp_item7 + int(py2v_integer_mul1(py2v_comp_item8, 10, 'nested_comprehension_scopes.py:6', 'multiplication'))) + int(py2v_integer_mul1(it, 100, 'nested_comprehension_scopes.py:6', 'multiplication')))
		})
	}))
	println([]int{len: 3, init: index}.map(fn (py2v_comp_item9 int) []int {
		return []int{len: 3, init: index}.map(fn [py2v_comp_item9] (py2v_comp_item10 int) int {
			return py2v_integer_inferred_sum1([]int{len: 3, init: index}.map(py2v_integer_mul1(int(py2v_integer_mul1(py2v_comp_item9, py2v_comp_item10, 'nested_comprehension_scopes.py:7', 'multiplication')), it, 'nested_comprehension_scopes.py:7', 'multiplication')), 0, 'nested_comprehension_scopes.py:7')
		})
	}))
	println([]int{len: 2, init: index}.map(fn (py2v_comp_item11 int) [][]int {
		return []int{len: 2, init: index}.map([]int{len: 2, init: index}.map(py2v_comp_item11 + it))
	}))
	println((xs.map(fn [ys] (py2v_comp_item12 int) []int {
		return ys.map(py2v_integer_mul1(py2v_comp_item12, it, 'nested_comprehension_scopes.py:9', 'multiplication'))
	})).str() + ' ' + (xs.filter(fn [ys] (py2v_comp_item13 int) bool {
		return (fn [py2v_comp_item13] (py2v_comp_values15 []int) bool {
			for py2v_comp_item14 in py2v_comp_values15 {
				if py2v_comp_item13 == py2v_comp_item14 { return true }
			}
			return false
		})(ys)
	})).str())
	println(py2v_integer_inferred_sum1(xs.map(fn [ys] (py2v_comp_item16 int) int {
		return py2v_integer_inferred_sum1(ys.map(py2v_integer_mul1(py2v_comp_item16, it, 'nested_comprehension_scopes.py:10', 'multiplication')), 0, 'nested_comprehension_scopes.py:10')
	}), 0, 'nested_comprehension_scopes.py:10'))
	println((if (fn [ys] (py2v_comp_values23 []int) bool {
		for py2v_comp_item20 in py2v_comp_values23 {
			if !((fn [py2v_comp_item20] (py2v_comp_values22 []int) bool {
				for py2v_comp_item21 in py2v_comp_values22 {
					if py2v_comp_item20 < py2v_comp_item21 { return true }
				}
				return false
			})(ys)) {
				return false
			}
		}
		return true
	})(xs) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (if (fn [ys] (py2v_comp_values30 []int) bool {
		for py2v_comp_item27 in py2v_comp_values30 {
			if (fn [py2v_comp_item27] (py2v_comp_values29 []int) bool {
				for py2v_comp_item28 in py2v_comp_values29 {
					if !(py2v_comp_item27 > py2v_comp_item28) { return false }
				}
				return true
			})(ys) {
				return true
			}
		}
		return false
	})(xs) {
		'True'
	} else {
		'False'
	}).str())
	println((arrays.min(xs.map(fn [ys] (py2v_comp_item31 int) int {
		return py2v_integer_inferred_sum1(ys.map(py2v_integer_mul1(py2v_comp_item31, it, 'nested_comprehension_scopes.py:12', 'multiplication')), 0, 'nested_comprehension_scopes.py:12')
	})) or { panic('!') }).str() + ' ' + (arrays.max(xs.filter(fn [ys] (py2v_comp_item32 int) bool {
		return (fn [py2v_comp_item32] (py2v_comp_values34 []int) bool {
			for py2v_comp_item33 in py2v_comp_values34 {
				if py2v_comp_item32 > py2v_comp_item33 { return true }
			}
			return false
		})(ys)
	})) or { panic('!') }).str())
	println(xs.filter(fn [ys] (py2v_comp_item38 int) bool {
		return (fn [py2v_comp_item38] (py2v_comp_values40 []int) bool {
			for py2v_comp_item39 in py2v_comp_values40 {
				if py2v_comp_item38 == py2v_comp_item39 { return true }
			}
			return false
		})(ys)
	}).clone())
	main_func()
}
