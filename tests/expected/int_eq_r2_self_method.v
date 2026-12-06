module main

pub struct Base {
}

fn (self Base) items() []int {
	return [3, 1, 2]
}

fn (self Base) run() {
	xs := self.items()
	println((xs.sorted()).str() + ' ' + (py2v_integer_sum1(xs, 0, 'int_eq_r2_self_method.py:7')).str() + ' ' + (if xs == [
		3,
		1,
		2,
	] {
		'True'
	} else {
		'False'
	}).str())
}

pub struct Child {
	Base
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

fn py2v_integer_sum1[T](items []T, start int, site string) int {
	$if (T is $int && T !is u64) || T is bool {
		mut total := start
		for item in items { total = py2v_integer_add1(total, int(item), site, 'sum') }
		return total
	} $else {
		$compile_error('py2v_unsupported_integer_sum: expected native integer elements')
	}
}

fn main() {
	Child{}.run()
}
