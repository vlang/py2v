module main

fn count(values []int) int {
	return values.len
}

fn made(xs []int, ys []int) []int {
	return py2v_distinct1(xs.map(py2v_integer_mul1(it, b, 'comp_multi_for_passed_on.py:6', 'multiplication')))
}

fn passed(xs []int, ys []int) {
	println(count(py2v_distinct1(xs.map(py2v_integer_mul1(it, b, 'comp_multi_for_passed_on.py:10', 'multiplication')))))
	seen := py2v_distinct1(xs.map(py2v_integer_mul1(it, b, 'comp_multi_for_passed_on.py:11', 'multiplication')))
	println(seen.len)
	println(seen)
	println(made(xs, ys).sorted())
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

fn main() {
	passed([3, 2, 1], [1, 2])
}
