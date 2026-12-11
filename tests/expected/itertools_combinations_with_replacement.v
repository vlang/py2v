module main

import arrays

fn checkouts(limit int) int {
	singles := arrays.append[int]([]int{len: 6 - 1, init: index + 1}.clone(), [7])
	doubles := arrays.append[int]([]int{len: 6 - 1, init: index + 1}.map(py2v_integer_mul1(2, it, 'itertools_combinations_with_replacement.py:11', 'multiplication')), [14])
	values := arrays.append[int](arrays.append[int](singles, doubles), [0])
	mut found := 0
	for double in doubles {
		py2v_seq1 := py2v_combinations_with_replacement1(values, 2)
		for py2v_item2 in py2v_seq1 {
			if py2v_item2.len != 2 { panic('ValueError: wrong number of values to unpack') }
			throw1 := py2v_item2[0]
			throw2 := py2v_item2[1]
			if int(double + throw1) + throw2 < limit {
				found = py2v_integer_add1(found, 1, 'itertools_combinations_with_replacement.py:17', 'addition')
			}
		}
	}
	return found
}

fn repeated(word string) []string {
	mut py2v_comp1 := []string{}
	py2v_seq3 := py2v_combinations_with_replacement1(word.runes().map(it.str()), 2)
	for py2v_item4 in py2v_seq3 {
		if py2v_item4.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item4[0]
		b := py2v_item4[1]
		py2v_comp1 << a + b
	}
	return py2v_comp1
}

fn dice(n int) {
	py2v_seq5 := py2v_combinations_with_replacement1(py2v_range_array1(0, py2v_range_bound1(n), 1), 3)
	for py2v_item6 in py2v_seq5 {
		a := py2v_item6[0]
		b := py2v_item6[1]
		c := py2v_item6[2]
		println('${a} ${b} ${c}')
	}
}

fn first_match(values []int, target int) int {
	mut answer := -1
	for combo in py2v_combinations_with_replacement1(values, 3) {
		if py2v_integer_sum1(combo, 0, 'itertools_combinations_with_replacement.py:33') == target {
			answer = py2v_integer_mul1(int(py2v_integer_mul1(combo[0], combo[1], 'itertools_combinations_with_replacement.py:34', 'multiplication')), combo[combo.len - 1], 'itertools_combinations_with_replacement.py:34', 'multiplication')
			break
		}
	}
	return answer
}

fn sizes(values []int) {
	for r in int(0) .. int(4) {
		mut n := 0
		py2v_pool7 := values
		for combo in py2v_combinations_with_replacement1(py2v_pool7, r) {
			py2v_old8 := n
			py2v_aug_result9 := py2v_integer_add1(py2v_old8, int(1 + combo.len), 'itertools_combinations_with_replacement.py:43', 'addition')
			n = py2v_aug_result9
		}
		println('${r} ${n}')
	}
}

fn nested(values []int) int {
	mut total := 0
	py2v_seq10 := py2v_combinations_with_replacement1(values, 2)
	for py2v_item11 in py2v_seq10 {
		if py2v_item11.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item11[0]
		b := py2v_item11[1]
		py2v_seq12 := py2v_combinations_with_replacement1([a, b], 2)
		for py2v_item13 in py2v_seq12 {
			if py2v_item13.len != 2 { panic('ValueError: wrong number of values to unpack') }
			c := py2v_item13[0]
			d := py2v_item13[1]
			total = py2v_integer_add1(total, int(py2v_integer_mul1(c, d, 'itertools_combinations_with_replacement.py:51', 'multiplication')), 'itertools_combinations_with_replacement.py:51', 'addition')
		}
	}
	return total
}

fn empty_inputs() {
	nothing := []int{}
	for empty in py2v_combinations_with_replacement1(nothing, 0) {
		println('one empty selection ${empty.len}')
	}
	for unseen in py2v_combinations_with_replacement1(nothing, 1) {
		println('never ${unseen.len}')
	}
	for larger in py2v_combinations_with_replacement1([5], 3) {
		println('more than the pool ${larger[0]} ${larger.len}')
	}
}

fn item() int {
	println('pool')
	return 1
}

fn size() int {
	println('size')
	return 2
}

fn order() {
	py2v_pool14 := [item(), 2]
	for t in py2v_combinations_with_replacement1(py2v_pool14, size()) {
		println(t.len)
		break
	}
}

fn main_func() {
	println(checkouts(20))
	println(repeated('xyz'))
	dice(3)
	println(first_match([4, 1, 3], 9))
	sizes([7, 7, 8])
	println(nested([1, 2, 3]))
	empty_inputs()
	order()
	for _ in py2v_combinations_with_replacement1(py2v_range_array1(py2v_range_bound1(3), py2v_range_bound1(0), py2v_range_bound1(-2)), 1) {
		println('discarded')
	}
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

struct Py2vCombinationsWithReplacement1[T] {
	pool []T
mut:
	indices []int
	started bool
	done    bool
}

fn py2v_combinations_with_replacement1[T](items []T, r int) Py2vCombinationsWithReplacement1[T] {
	if r < 0 {
		panic('ValueError: r cannot be negative')
	}
	if i64(r) > i64(9223372036854775807) / i64(sizeof(int)) {
		panic('MemoryError')
	}
	return Py2vCombinationsWithReplacement1[T]{
		pool:    items.clone()
		indices: []int{len: r}
		done:    items.len == 0 && r > 0
	}
}

fn (mut c Py2vCombinationsWithReplacement1[T]) next() ?[]T {
	if c.done {
		return none
	}
	if c.started {
		n, r := c.pool.len, c.indices.len
		mut i := r - 1
		for i >= 0 && c.indices[i] == n - 1 {
			i--
		}
		if i < 0 {
			c.done = true
			return none
		}
		c.indices[i]++
		for j in i + 1 .. r {
			c.indices[j] = c.indices[i]
		}
	}
	c.started = true
	return c.indices.map(c.pool[it])
}

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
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

fn py2v_integer_sum1[T](items []T, start int, site string) int {
	$if (T is $int && T !is u64) || T is bool {
		mut total := start
		for item in items { total = py2v_integer_add1(total, int(item), site, 'sum') }
		return total
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn main() {
	main_func()
}
