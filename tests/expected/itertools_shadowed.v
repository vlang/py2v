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

fn own_permutations() int {
	permutations := fn (items []int) [][]int {
		return [items, py2v_slice_step1(items, ?int(none), ?int(none), -1)]
	}
	mut total := 0
	for perm in permutations([1, 2]) {
		py2v_old3 := total
		py2v_aug_result4 := py2v_integer_add1(py2v_old3, perm[0], 'itertools_shadowed.py:22', 'addition')
		total = py2v_aug_result4
	}
	return total
}

fn own_selections() int {
	combinations_with_replacement := fn (items []int, r int) [][]int {
		return [items, [r, r]]
	}
	mut total := 0
	py2v_seq5 := combinations_with_replacement([2, 3], 2)
	for py2v_item6 in py2v_seq5 {
		if py2v_item6.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item6[0]
		b := py2v_item6[1]
		total = py2v_integer_add1(total, int(py2v_integer_mul1(a, b, 'itertools_shadowed.py:32', 'multiplication')), 'itertools_shadowed.py:32', 'addition')
	}
	return total
}

fn library() int {
	mut total := 0
	for perm in py2v_permutations1([1, 2]) {
		py2v_old7 := total
		py2v_aug_result8 := py2v_integer_add1(py2v_old7, perm[0], 'itertools_shadowed.py:39', 'addition')
		total = py2v_aug_result8
	}
	py2v_seq9 := py2v_combinations1([1, 2, 3], 2)
	for py2v_item10 in py2v_seq9 {
		if py2v_item10.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item10[0]
		b := py2v_item10[1]
		total = py2v_integer_add1(total, int(py2v_integer_mul1(a, b, 'itertools_shadowed.py:41', 'multiplication')), 'itertools_shadowed.py:41', 'addition')
	}
	py2v_seq11 := py2v_product1([[1], [2]], 1)
	for py2v_item12 in py2v_seq11 {
		if py2v_item12.len != 2 { panic('ValueError: wrong number of values to unpack') }
		c := py2v_item12[0]
		d := py2v_item12[1]
		total = py2v_integer_add1(total, int(c + d), 'itertools_shadowed.py:43', 'addition')
	}
	py2v_seq13 := py2v_combinations_with_replacement1([1, 2], 2)
	for py2v_item14 in py2v_seq13 {
		if py2v_item14.len != 2 { panic('ValueError: wrong number of values to unpack') }
		e := py2v_item14[0]
		f := py2v_item14[1]
		total = py2v_integer_add1(total, int(py2v_integer_mul1(e, f, 'itertools_shadowed.py:45', 'multiplication')), 'itertools_shadowed.py:45', 'addition')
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

struct Py2vPermutations1[T] {
	pool []T
	r    int
mut:
	indices []int
	cycles  []int
	started bool
	done    bool
}

fn py2v_permutations1[T](items []T, size ...int) Py2vPermutations1[T] {
	r := if size.len > 0 { size[0] } else { items.len }
	if r < 0 {
		panic('ValueError: r must be non-negative')
	}
	if i64(r) > i64(9223372036854775807) / i64(sizeof(int)) {
		panic('MemoryError')
	}
	return Py2vPermutations1[T]{
		pool:    items.clone()
		r:       r
		indices: []int{len: items.len, init: index}
		cycles:  []int{len: r, init: items.len - index}
		done:    r > items.len
	}
}

fn (mut c Py2vPermutations1[T]) next() ?[]T {
	if c.done {
		return none
	}
	if c.started {
		n := c.pool.len
		mut i := c.r - 1
		for i >= 0 {
			c.cycles[i]--
			if c.cycles[i] > 0 {
				j := n - c.cycles[i]
				c.indices[i], c.indices[j] = c.indices[j], c.indices[i]
				break
			}
			first := c.indices[i]
			c.indices.delete(i)
			c.indices << first
			c.cycles[i] = n - i
			i--
		}
		if i < 0 {
			c.done = true
			return none
		}
	}
	c.started = true
	return c.indices[..c.r].map(c.pool[it])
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

fn main() {
	println('${own()} ${own_permutations()} ${own_selections()} ${library()}')
}
