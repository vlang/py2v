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

pub struct Tally {
pub mut:
	best           Any
	total          Any
	rounds         int
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Tally) py2v_equal1(b Tally) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Tally) == (b Tally) bool {
	return a.py2v_equal1(b)
}

fn (mut self Tally) init() {
	self.best = pyrt.none_
	self.total = pyrt.none_
	self.rounds = 0
}

fn (mut self Tally) record(score int) {
	if pyrt.is_none(self.best) || self.best < pyrt.box(score) {
		self.best = score
	}
	if pyrt.is_none(self.total) {
		self.total = score
	} else {
		self.total = pyrt.plus(self.total, pyrt.box(score))
	}
	self.rounds += 1
}

fn (self Tally) ahead(score int) bool {
	return Any(pyrt.box(score)) < self.best
}

fn (self Tally) summary() string {
	return 'best ${pyrt.str(self.best)} of ${self.rounds}'
}

pub fn py2v_new_tally() Tally {
	mut py2v_instance := Tally{}
	py2v_instance.init()
	return py2v_instance
}

fn main() {
	mut t := py2v_new_tally()
	println('${pyrt.str(t.best)} ${pyrt.str(t.total)}')
	for s in [3, 9, 4] {
		t.record(s)
	}
	println('${pyrt.str(t.best)} ${pyrt.str(t.total)}')
	println([(if t.ahead(5) { 'True' } else { 'False' }).str(),
		(if t.ahead(12) { 'True' } else { 'False' }).str()].join(' '))
	println(t.summary())
	t.total = pyrt.plus(t.total, pyrt.box(0.5))
	println(pyrt.str(t.total))
}
