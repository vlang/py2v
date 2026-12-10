module main

import arrays

fn bits(n int) {
	for word in py2v_product1([[0, 1]], n) {
		println((py2v_integer_sum1(word, 0, 'itertools_product.py:10')).str() + ' ' + (word.len).str())
	}
}

fn pairs(first string, second string) []string {
	mut py2v_comp1 := []string{}
	py2v_seq1 := py2v_product1([first.runes().map(it.str()), second.runes().map(it.str())], 1)
	for py2v_item2 in py2v_seq1 {
		if py2v_item2.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item2[0]
		b := py2v_item2[1]
		py2v_comp1 << a + b
	}
	return py2v_comp1
}

fn frequencies(sides int, dice int) []int {
	mut totals := [0].repeat(int(py2v_integer_mul1(sides, dice, 'itertools_product.py:18', 'multiplication')) + 1)
	faces := py2v_range_array1(py2v_range_bound1(1), py2v_range_bound1(sides + 1), 1)
	for numbers in py2v_product1([faces], dice) {
		mut py2v_container3 := &totals
		py2v_index4 := py2v_integer_sum1(numbers, 0, 'itertools_product.py:21')
		py2v_old5 := (*py2v_container3)[py2v_index4]
		py2v_aug_result6 := py2v_integer_add1(py2v_old5, 1, 'itertools_product.py:21', 'addition')
		(*py2v_container3)[py2v_index4] = py2v_aug_result6
	}
	return totals
}

fn first_key(target int) int {
	for key in py2v_product1([[]int{len: 123 - 97, init: index + 97}], 3) {
		if int(py2v_integer_mul1(key[0], key[1], 'itertools_product.py:27', 'multiplication')) - key[2] == target {
			return int(key[0] + key[1]) + key[2]
		}
	}
	return -1
}

fn empty_cases() {
	mut n := 0
	for empty in py2v_product1([][]int{}, 1) {
		py2v_old7 := n
		py2v_aug_result8 := py2v_integer_add1(py2v_old7, int(1 + empty.len), 'itertools_product.py:35', 'addition')
		n = py2v_aug_result8
	}
	for empty in py2v_product1([[1, 2]], 0) {
		py2v_old9 := n
		py2v_aug_result10 := py2v_integer_add1(py2v_old9, int(10 + empty.len), 'itertools_product.py:37', 'addition')
		n = py2v_aug_result10
	}
	nothing := []int{}
	for never in py2v_product1([[1, 2], nothing], 1) {
		py2v_old11 := n
		py2v_aug_result12 := py2v_integer_add1(py2v_old11, int(100 + never.len), 'itertools_product.py:40', 'addition')
		n = py2v_aug_result12
	}
	println(n)
}

fn grid(width int, height int) int {
	mut total := 0
	py2v_seq13 := py2v_product1([py2v_range_array1(0, py2v_range_bound1(width), 1),
		py2v_range_array1(0, py2v_range_bound1(height), 1)], 1)
	for py2v_item14 in py2v_seq13 {
		if py2v_item14.len != 2 { panic('ValueError: wrong number of values to unpack') }
		x := py2v_item14[0]
		y := py2v_item14[1]
		py2v_seq15 := py2v_product1([[x, y], [1], [x + y]], 1)
		for py2v_item16 in py2v_seq15 {
			a := py2v_item16[0]
			b := py2v_item16[1]
			c := py2v_item16[2]
			total = py2v_integer_add1(total, int(int(py2v_integer_mul1(a, b, 'itertools_product.py:48', 'multiplication')) + c), 'itertools_product.py:48', 'addition')
		}
	}
	return total
}

fn main_func() {
	bits(3)
	println(pairs('ab', 'xyz'))
	println(frequencies(4, 3))
	println(first_key(9000))
	empty_cases()
	println(grid(3, 2))
}

struct Py2vProduct1[T] {
	pools [][]T
mut:
	indices []int
	started bool
	done    bool
}

fn py2v_product1[T](pools [][]T, repeat int) Py2vProduct1[T] {
	if repeat < 0 {
		panic('ValueError: repeat argument cannot be negative')
	}
	mut copies := [][]T{}
	for _ in 0 .. repeat {
		for pool in pools {
			copies << pool.clone()
		}
	}
	return Py2vProduct1[T]{
		pools:   copies
		indices: []int{len: copies.len}
		done:    copies.any(it.len == 0)
	}
}

fn (mut c Py2vProduct1[T]) next() ?[]T {
	if c.done {
		return none
	}
	if c.started {
		mut i := c.pools.len - 1
		for i >= 0 {
			c.indices[i]++
			if c.indices[i] < c.pools[i].len {
				break
			}
			c.indices[i] = 0
			i--
		}
		if i < 0 {
			c.done = true
			return none
		}
	}
	c.started = true
	return []T{len: c.pools.len, init: c.pools[index][c.indices[index]]}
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

fn main() {
	main_func()
}
