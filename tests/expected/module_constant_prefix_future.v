module main

const z = 2

const a = z + 3

const names = [z, a]

fn f() int {
	return a
}

fn g() int {
	return int(int(py2v_integer_mul1(names[0], 10, 'module_constant_prefix_future.py:15', 'multiplication')) + names[1]) + names.len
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
	println('${f()} ${g()}')
}
