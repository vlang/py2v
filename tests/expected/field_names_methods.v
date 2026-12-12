module main

interface Shape {
	area() int
}

pub struct Sq {
pub mut:
	n   int
	log []string
}

fn (mut self Sq) init(n int) {
	self.n = n
	self.log = []string{}
}

fn (self Sq) area() int {
	return py2v_integer_mul1(self.n, self.n, 'field_names_methods.py:14', 'multiplication')
}

fn (self Sq) n_2() int {
	return self.n
}

fn (self Sq) init_2() string {
	return 'init'
}

fn (mut self Sq) grow(k int) {
	self.n += k
	self.log << 'grow'
}

// @staticmethod
fn Sq.make(k int) Sq {
	return py2v_new_sq(k)
}

pub fn py2v_new_sq(n int) Sq {
	mut py2v_instance := Sq{}
	py2v_instance.init(n)
	return py2v_instance
}

pub struct Big {
	Sq
}

fn (self Big) area() int {
	return py2v_integer_mul1(self.Sq.area(), 10, 'field_names_methods.py:33', 'multiplication')
}

fn (self Big) twice() int {
	return py2v_integer_mul1(self.area(), 2, 'field_names_methods.py:36', 'multiplication')
}

pub fn py2v_new_big(n int) Big {
	mut py2v_instance := Big{}
	py2v_instance.init(n)
	return py2v_instance
}

fn total(s Shape) int {
	return s.area()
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
	mut s := py2v_new_sq(3)
	s.grow(1)
	println('${s.area()} ${s.n_2()} ${s.init_2()} ${s.log} ${total(s)}')
	println(Sq.make(5).area())
	b := py2v_new_big(2)
	println('${b.area()} ${b.twice()} ${total(b)}')
	println([([s.area(), b.area()]).str(), (if s.area() == 16 { 'True' } else { 'False' }).str()].join(' '))
}
