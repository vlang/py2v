module main

pub struct Pair {
pub mut:
	n_2         int
	n           int
	type_2      string
	match_2     int
	in_2        []int
	init_2      int
	str_2       string
	set_x       int
	poly_a      []int
	len_a       int
	max_        int
	row_count_2 int
	row_count   int
}

fn (mut self Pair) init(a int, b int) {
	self.n_2 = a
	self.n = b
	self.type_2 = 't'
	self.match_2 = a + b
	self.in_2 = [int(a), b]
	self.init_2 = py2v_integer_mul1(a, 10, 'field_names_collide.py:8', 'multiplication')
	self.str_2 = 's'
	self.set_x = 7
	self.poly_a = [int(a)]
	self.len_a = 1
	self.max_ = 9
	self.row_count_2 = 2
	self.row_count = 3
}

fn (self Pair) show() string {
	return '${self.n_2} ${self.n} ${self.type_2} ${self.match_2} ${self.in_2}'
}

fn (self Pair) str() string {
	return 'Pair(${self.n_2}, ${self.n}, ${self.str_2})'
}

pub fn py2v_new_pair(a int, b int) Pair {
	mut py2v_instance := Pair{}
	py2v_instance.init(a, b)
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
	mut p := py2v_new_pair(1, 2)
	println('${p.show()} ${p}')
	println('${p.init_2} ${p.str_2} ${p.set_x} ${p.poly_a} ${p.len_a} ${p.max_} ${p.row_count_2} ${p.row_count}')
	p.n = 7
	p.n_2 += 5
	println('${p.n_2} ${p.n}')
}
