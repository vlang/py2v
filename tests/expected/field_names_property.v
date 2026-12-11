module main

pub struct Rect {
pub mut:
	w int
	h int
}

fn (mut self Rect) init(w int, h int) {
	self.w = w
	self.h = h
}

fn (self Rect) Area() int {
	return py2v_integer_mul1(self.w, self.h, 'field_names_property.py:8', 'multiplication')
}

pub fn py2v_new_rect(w int, h int) Rect {
	mut py2v_instance := Rect{}
	py2v_instance.init(w, h)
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
	r := py2v_new_rect(2, 5)
	println(r.area())
}
