module main

import arrays
import math

fn first_square_over(limit int) int {
	for n := 1; ; n++ {
		if py2v_integer_mul1(n, n, 'itertools_count.py:10', 'multiplication') > limit {
			return n
		}
	}
	return -1
}

fn countdown() []int {
	mut seen := []int{}
	for k := 10; ; k -= 3 {
		if k < 0 {
			break
		}
		seen << k
	}
	return seen
}

fn from_zero() int {
	mut z := 0
	mut py2v_bound1 := false
	for z_ := 0; ; z_++ {
		z = z_
		py2v_bound1 = true
		if z_ == 3 {
			break
		}
	}
	if !py2v_bound1 { py2v_unbound_local1('z') }
	return z
}

fn from_length(items []string) int {
	mut total := 0
	for i := items.len; ; i++ {
		if i > 5 {
			break
		}
		total = py2v_integer_add1(total, i, 'itertools_count.py:36', 'addition')
	}
	return total
}

fn from_parameter(start int) int {
	for n := start; ; n = py2v_integer_add1(n, 2, 'itertools_count.py:41', 'addition') {
		if math.modulo_floored[int](n, 7) == 0 {
			return n
		}
	}
	return -1
}

fn nested(limit int) int {
	mut found := 0
	for i := 1; ; i++ {
		for j := i; ; j = py2v_integer_add1(j, 1, 'itertools_count.py:50', 'addition') {
			if j > i + 2 {
				break
			}
			found = py2v_integer_add1(found, j, 'itertools_count.py:53', 'addition')
		}
		if i == limit {
			break
		}
	}
	return found
}

fn evens() []int {
	mut out := []int{}
	for n := 0; ; n++ {
		if n > 6 {
			break
		}
		if math.modulo_floored[int](n, 2) != 0 {
			continue
		}
		out << n
	}
	return out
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

@[noreturn]
fn py2v_unbound_local1(var_name string) {
	flush_stdout()
	eprintln("UnboundLocalError: cannot access local variable '${var_name}' where it is not associated with a value")
	exit(1)
}

@[inline]
fn py2v_integer_add1(a int, b int, site string, operation string) int {
	max := int(9223372036854775807)
	min := -max - 1
	if (b > 0 && a > max - b) || (b < 0 && a < min - b) { py2v_integer_overflow1(site, operation) }
	return a + b
}

fn main() {
	println(first_square_over(50))
	println(countdown())
	println(from_zero())
	println(from_length(['a', 'b']))
	println(from_parameter(3))
	println(nested(3))
	println(evens())
	for py2v_count_item2 := 5; ; py2v_count_item2++ {
		println('once')
		break
	}
}
