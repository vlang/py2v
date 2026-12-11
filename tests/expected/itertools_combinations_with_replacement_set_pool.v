module main

import arrays

// py2v: module-level list refusal: <module@6>: 6: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

// py2v: module-level list refusal: <module@9>: 9: shared list passed to an unresolved call; cannot preserve native list identity at this boundary

const py2v_list_identity_module_guard1 = py2v_unsupported_list_identity_module1()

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
	xs := py2v_distinct1([3, 1, 2])
	for t in f(xs, 2) {
		println('${t[0]} ${t[1]}')
	}
	doubled := py2v_distinct1([3, 1, 2].map(py2v_integer_mul1(it, 2, 'itertools_combinations_with_replacement_set_pool.py:8', 'multiplication')))
	py2v_seq1 := f(doubled, 2)
	for py2v_item2 in py2v_seq1 {
		if py2v_item2.len != 2 { panic('ValueError: wrong number of values to unpack') }
		a := py2v_item2[0]
		b := py2v_item2[1]
		println('${a} ${b}')
	}
}
