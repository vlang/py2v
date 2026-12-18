module main

pub struct Counter {
pub mut:
	total int
}

fn (mut self Counter) init() {
	self.total = 0
}

fn (mut self Counter) extend() {
	self.total += 1
}

pub fn py2v_new_counter() Counter {
	mut py2v_instance := Counter{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Single {
pub mut:
	items []int
}

fn (mut self Single) init() {
	self.items = []int{}
}

fn (mut self Single) extend(x int) int {
	self.items << [x, py2v_integer_mul1(x, 10, 'list_extend_guard.py:15', 'multiplication')]
	return self.items.len
}

pub fn py2v_new_single() Single {
	mut py2v_instance := Single{}
	py2v_instance.init()
	return py2v_instance
}

pub struct Pair {
pub mut:
	sum int
}

fn (mut self Pair) init() {
	self.sum = 0
}

fn (mut self Pair) extend(a int, b int) {
	self.sum += py2v_integer_mul1(a, b, 'list_extend_guard.py:24', 'multiplication')
}

pub fn py2v_new_pair() Pair {
	mut py2v_instance := Pair{}
	py2v_instance.init()
	return py2v_instance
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
	mut xs := [1, 2]
	xs << [3, 4]
	other := [5, 6]
	xs << other
	xs << xs
	println(xs)
	mut c := py2v_new_counter()
	c.extend()
	c.extend()
	println(c.total)
	mut s := py2v_new_single()
	s.extend(4)
	println('${s.extend(7)} ${s.items}')
	mut p := py2v_new_pair()
	p.extend(3, 5)
	p.extend(2, 4)
	println(p.sum)
}
