module main

fn sorted(values []int) int {
	return py2v_integer_mul1(values.len, 100, 'comp_multi_for_review_user_sorted.py:2', 'multiplication')
}

fn counted(xs []int, ys []int) int {
	mut py2v_comp1 := []int{}
	for x in xs {
		for y in ys {
			py2v_comp1 << x + y
		}
	}
	return sorted(py2v_distinct1(py2v_comp1))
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
	println(counted([1, 2], [2, 3]))
}
