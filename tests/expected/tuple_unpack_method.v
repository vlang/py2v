module main

pub struct Box {
pub mut:
	n    int
	low  int
	high int
}

fn (mut self Box) init(n int) {
	self.n = n
	self.low = 0
	self.high = 0
}

fn (mut self Box) fill() {
	self.low, self.high = bounds(self.n)
}

fn (self Box) show() {
	first, second := self.pair()
	println('${first} ${second} ${self.low} ${self.high}')
}

fn (self Box) pair() (int, int) {
	return self.n, py2v_integer_mul1(self.n, 2, 'tuple_unpack_method.py:19', 'multiplication')
}

pub fn py2v_new_box(n int) Box {
	mut py2v_instance := Box{}
	py2v_instance.init(n)
	return py2v_instance
}

fn bounds(n int) (int, int) {
	return n - 1, n + 1
}

fn main_func() {
	mut box := py2v_new_box(3)
	box.fill()
	box.show()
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
	main_func()
}
