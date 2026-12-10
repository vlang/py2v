module main

import arrays

fn own() int {
	combinations := fn (items []int, r int) [][]int {
		return [items[..r], items[r..]]
	}
	mut total := 0
	for combo in combinations([1, 2, 3], 1) {
		py2v_old1 := total
		py2v_aug_result2 := py2v_integer_add1(py2v_old1, combo[0], 'itertools_shadowed.py:12', 'addition')
		total = py2v_aug_result2
	}
	return total
}

fn library() int {
	mut total := 0
	py2v_seq3 := py2v_combinations1([1, 2, 3], 2)
	for py2v_item4 in py2v_seq3 {
		if py2v_item4.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item4[0]
		b := py2v_item4[1]
		total = py2v_integer_add1(total, int(py2v_integer_mul1(a, b, 'itertools_shadowed.py:19', 'multiplication')), 'itertools_shadowed.py:19', 'addition')
	}
	py2v_seq5 := py2v_product1([[1], [2]], 1)
	for py2v_item6 in py2v_seq5 {
		if py2v_item6.len != 2 { panic('ValueError: wrong number of values to unpack') }
		c := py2v_item6[0]
		d := py2v_item6[1]
		total = py2v_integer_add1(total, int(c + d), 'itertools_shadowed.py:21', 'addition')
	}
	return total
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
fn py2v_integer_mul1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (a > 0 && ((b > 0 && a > max / b) || b < min / a)) || (a < 0 && ((b > 0 && a < min / b) || (b < 0 && a < max / b))) {
		py2v_integer_overflow1(site, operation)
	}
	return a * b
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

fn main() {
	println('${own()} ${library()}')
}
