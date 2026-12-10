module main

fn shown(xs []int, ys []int) {
	println(py2v_distinct1(xs.map(py2v_integer_mul1(it, b, 'comp_multi_for_shown.py:2', 'multiplication'))))
	println((py2v_distinct1(xs.map(py2v_integer_mul1(it, b, 'comp_multi_for_shown.py:3', 'multiplication')))).str())
	println(py2v_distinct1(xs.map(py2v_integer_mul1(it, b, 'comp_multi_for_shown.py:4', 'multiplication'))).clone())
	println('${py2v_distinct1(xs.map(py2v_integer_mul1(it, b, 'comp_multi_for_shown.py:5', 'multiplication')))}')
	println([py2v_distinct1(xs.map(py2v_integer_mul1(it, b, 'comp_multi_for_shown.py:6', 'multiplication')))])
	for item in py2v_unsupported_set_iteration('native set iteration cannot preserve CPython order') {
		println(item)
	}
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
	shown([3, 2, 1], [1, 2])
}
