module main

const base_rows = 2

pub struct Base {
}

fn (self Base) rows() int {
	return py2v_integer_mul1(self.rows_2, 10, 'field_names_class_constant_override.py:5', 'multiplication')
}

const over_rows = 7

pub struct Over {
	Base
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
	println([(Base{}.rows()).str(), (Over{}.rows()).str()].join(' '))
}
