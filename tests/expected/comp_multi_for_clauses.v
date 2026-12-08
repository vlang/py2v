module main

import math

fn pairs(s []string, t []string) []string {
	mut py2v_comp1 := []string{}
	for a in s {
		for b in t {
			py2v_comp1 << a + b
		}
	}
	return py2v_comp1
}

fn triples(xs []int, ys []int, zs []int) []int {
	mut py2v_comp2 := []int{}
	for x in xs {
		for y in ys {
			for z in zs {
				py2v_comp2 << int(int(py2v_integer_mul1(x, 100, 'comp_multi_for_clauses.py:6', 'multiplication')) + int(py2v_integer_mul1(y, 10, 'comp_multi_for_clauses.py:6', 'multiplication'))) + z
			}
		}
	}
	return py2v_comp2
}

fn filtered(xs []int, ys []int) []int {
	mut py2v_comp3 := []int{}
	for x in xs {
		if x > 1 {
			for y in ys {
				if y != x {
					py2v_comp3 << x + y
				}
			}
		}
	}
	return py2v_comp3
}

fn flatten(rows [][]int) []int {
	mut py2v_comp4 := []int{}
	for row in rows {
		for v_ in row {
			if math.modulo_floored[int](v_, 2) == 1 {
				py2v_comp4 << v_
			}
		}
	}
	return py2v_comp4
}

fn products(xs []int, ys []int) {
	mut py2v_comp5 := []int{}
	for a in xs {
		for b in ys {
			py2v_comp5 << py2v_integer_mul1(a, b, 'comp_multi_for_clauses.py:18', 'multiplication')
		}
	}
	println('${py2v_distinct1(py2v_comp5).sorted()}')
}

fn unique_pairs(s []string, t []string) int {
	mut py2v_comp6 := []string{}
	for a in s {
		for b in t {
			if a != b {
				py2v_comp6 << a + b
			}
		}
	}
	return py2v_distinct1(py2v_comp6).len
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

fn py2v_distinct1[T](a []T) []T {
	mut b := []T{cap: a.len}
	for v in a {
		if v !in b {
			b << v
		}
	}
	return b
}

fn main() {
	println(pairs(['a', 'b'], ['x', 'y']))
	println(triples([1, 2], [3, 4], [5, 6]))
	println(filtered([1, 2, 3], [2, 3]))
	println(unique_pairs(['a', 'b'], ['a', 'b']))
	println(flatten([[1, 2, 3], [4, 5], [7]]))
	products([1, 2, 3], [2, 3])
}
