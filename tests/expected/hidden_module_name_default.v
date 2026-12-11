module main

fn total(n int) int {
	mut s := 0
	py2v_range_stop1 := int(n)
	for i in int(0) .. py2v_range_stop1 {
		s = py2v_integer_add1(s, i, 'hidden_module_name_default.py:7', 'addition')
	}
	return s
}

fn twice(x int) int {
	n := py2v_integer_mul1(x, 2, 'hidden_module_name_default.py:12', 'multiplication')
	return n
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
	n := 10
	println('${total(n)} ${total(4)} ${twice(5)} ${n}')
}
