module main

import arrays

fn own() int {
	count := fn (start int) []int {
		return [start, start + 1]
	}
	mut total := 0
	for n in count(4) {
		total = py2v_integer_add1(total, n, 'itertools_count_shadowed.py:12', 'addition')
	}
	return total
}

fn library() int {
	for n := 4; ; n++ {
		if n > 5 {
			return n
		}
	}
	return 0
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

fn main() {
	println('${own()} ${library()}')
}
