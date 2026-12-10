module main

import arrays
import strconv

fn pairs_with_sum(arr []int, req_sum int) int {
	mut py2v_comp1 := []int{}
	py2v_seq1 := py2v_combinations1(arr, 2)
	for py2v_item2 in py2v_seq1 {
		if py2v_item2.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item2[0]
		b := py2v_item2[1]
		if a + b == req_sum {
			py2v_comp1 << 1
		}
	}
	return py2v_comp1.len
}

fn triples(n int) {
	py2v_seq3 := py2v_combinations1(py2v_range_array1(0, py2v_range_bound1(n), 1), 3)
	for py2v_item4 in py2v_seq3 {
		a := py2v_item4[0]
		b := py2v_item4[1]
		c := py2v_item4[2]
		println('${a} ${b} ${c}')
	}
}

fn letters(word string) []string {
	mut py2v_comp2 := []string{}
	for pair in py2v_combinations1(word.runes().map(it.str()), 2) {
		py2v_comp2 << pair.join('')
	}
	return py2v_comp2
}

fn first_match(values []int, target int) int {
	for pair in py2v_combinations1(values, 2) {
		if py2v_integer_sum1(pair, 0, 'itertools_combinations.py:23') == target {
			return py2v_integer_mul1(pair[0], pair[1], 'itertools_combinations.py:24', 'multiplication')
		}
	}
	return -1
}

fn sizes(values []int) {
	py2v_range_stop5 := int(values.len + 2)
	for r in int(0) .. py2v_range_stop5 {
		mut n := 0
		for combo in py2v_combinations1(values, r) {
			py2v_old6 := n
			py2v_aug_result7 := py2v_integer_add1(py2v_old6, int(1 + combo.len), 'itertools_combinations.py:32', 'addition')
			n = py2v_aug_result7
		}
		println('${r} ${n}')
	}
}

fn nested(values []int) int {
	mut total := 0
	py2v_seq8 := py2v_combinations1(values, 2)
	for py2v_item9 in py2v_seq8 {
		if py2v_item9.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item9[0]
		b := py2v_item9[1]
		py2v_seq10 := py2v_combinations1([a, b, a + b], 2)
		for py2v_item11 in py2v_seq10 {
			if py2v_item11.len != 2 { panic('ValueError: wrong number of values to unpack') }
			c := py2v_item11[0]
			d := py2v_item11[1]
			total = py2v_integer_add1(total, int(py2v_integer_mul1(c, d, 'itertools_combinations.py:40', 'multiplication')), 'itertools_combinations.py:40', 'addition')
		}
	}
	return total
}

fn empty_inputs() {
	nothing := []int{}
	for combo in py2v_combinations1(nothing, 0) {
		println('one empty combination ${combo.len}')
	}
	for combo in py2v_combinations1([1, 2], 3) {
		println('never ${combo.len}')
	}
}

fn totals(values []int) []int {
	mut py2v_comp3 := []int{}
	py2v_seq12 := py2v_combinations1(values, 2)
	for py2v_item13 in py2v_seq12 {
		if py2v_item13.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item13[0]
		b := py2v_item13[1]
		py2v_comp3 << a + b
	}
	return py2v_distinct1(py2v_comp3).sorted()
}

fn readers(values []f64) {
	for combo in py2v_combinations1(values, 2) {
		println((py2v_float_text1(arrays.max(combo) or { panic('!') })).str() + ' ' + (py2v_float_text1(arrays.min(combo) or { panic('!') })).str() + ' ' + (combo.sorted()).str() + ' ' + (combo.clone()).str())
		for item in combo {
			println(py2v_float_text1(item))
		}
	}
}

fn main_func() {
	println(pairs_with_sum([1, 5, 7, 1], 6))
	triples(5)
	println(letters('abcd'))
	println(first_match([3, 9, 4, 6, 2], 10))
	sizes([7, 7, 8])
	println(nested([1, 2, 3]))
	empty_inputs()
	println(totals([1, 2, 3, 4]))
	readers([2.5, 1.0, 3.0])
}

struct Py2vCombinations1[T] {
	pool []T
mut:
	indices []int
	started bool
	done    bool
}

fn py2v_combinations1[T](items []T, r int) Py2vCombinations1[T] {
	if r < 0 {
		panic('ValueError: r must be non-negative')
	}
	return Py2vCombinations1[T]{
		pool:    items.clone()
		indices: []int{len: r, init: index}
		done:    r > items.len
	}
}

fn (mut c Py2vCombinations1[T]) next() ?[]T {
	if c.done {
		return none
	}
	if c.started {
		n, r := c.pool.len, c.indices.len
		mut i := r - 1
		for i >= 0 && c.indices[i] == i + n - r {
			i--
		}
		if i < 0 {
			c.done = true
			return none
		}
		c.indices[i]++
		for j in i + 1 .. r {
			c.indices[j] = c.indices[j - 1] + 1
		}
	}
	c.started = true
	return c.indices.map(c.pool[it])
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

fn py2v_distinct1[T](a []T) []T {
	mut b := []T{cap: a.len}
	for v in a {
		if v !in b {
			b << v
		}
	}
	return b
}

fn py2v_float_text1[T](value T) string {
	$if T is $float {
		scientific := strconv.f64_to_str(f64(value), 16)
		marker := scientific.index('e') or { return scientific.trim_left('+') }
		exponent := scientific[marker + 1..].int()
		if exponent < -4 || exponent >= 16 {
			return scientific
		}
		sign := if scientific.starts_with('-') { '-' } else { '' }
		digits := scientific[sign.len..marker].replace('.', '')
		point := exponent + 1
		if point <= 0 {
			return sign + '0.' + '0'.repeat(-point) + digits
		}
		if point >= digits.len {
			return sign + digits + '0'.repeat(point - digits.len) + '.0'
		}
		return sign + digits[..point] + '.' + digits[point..]
	} $else {
		return value.str()
	}
}

fn main() {
	main_func()
}
