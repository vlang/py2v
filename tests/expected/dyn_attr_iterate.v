module main

import pyrt

type Any = pyrt.Value

fn (a Any) + (b Any) Any {
	return pyrt.add(a, b) or { panic(err) }
}

fn (a Any) - (b Any) Any {
	return pyrt.sub(a, b) or { panic(err) }
}

fn (a Any) * (b Any) Any {
	return pyrt.mul(a, b) or { panic(err) }
}

fn (a Any) / (b Any) Any {
	return pyrt.truediv(a, b) or { panic(err) }
}

fn (a Any) % (b Any) Any {
	return pyrt.mod(a, b) or { panic(err) }
}

fn (a Any) < (b Any) bool {
	return pyrt.lt(a, b) or { panic(err) }
}

pub struct Flags {
pub mut:
	flag           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Flags) py2v_equal1(b Flags) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Flags) == (b Flags) bool {
	return a.py2v_equal1(b)
}

fn (mut self Flags) init(n int) {
	self.flag = pyrt.box([pyrt.box(0)].repeat(n))
	pyrt.set_index(self.flag, pyrt.box(0), pyrt.box(true))
}

fn (self Flags) lit() int {
	mut seen := 0
	for value in pyrt.elements(self.flag) {
		if pyrt.truth(value) {
			seen = py2v_integer_add1(seen, 1, 'dyn_attr_iterate.py:10', 'addition')
		}
	}
	return seen
}

fn (self Flags) below(bound int) int {
	mut seen := 0
	for value in pyrt.elements(self.flag) {
		if !pyrt.eq(value, pyrt.box('x')) && Any(value) < pyrt.box(bound) {
			seen = py2v_integer_add1(seen, 1, 'dyn_attr_iterate.py:17', 'addition')
		}
	}
	return seen
}

fn (self Flags) show() {
	for value in pyrt.elements(self.flag) {
		println(pyrt.str(value))
	}
}

pub fn py2v_new_flags(n int) Flags {
	mut py2v_instance := Flags{}
	py2v_instance.init(n)
	return py2v_instance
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
	f := py2v_new_flags(4)
	pyrt.set_index(f.flag, pyrt.box(2), pyrt.box('x'))
	pyrt.set_index(f.flag, pyrt.box(3), pyrt.box(7))
	println('${f.lit()} ${f.below(5)} ${pyrt.length(f.flag)}')
	f.show()
}
