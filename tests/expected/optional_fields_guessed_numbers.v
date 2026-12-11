module main

import pyrt

type Any = pyrt.Value

pub struct Gauge {
pub mut:
	reading        Any
	count          int
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Gauge) py2v_equal1(b Gauge) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Gauge) == (b Gauge) bool {
	return a.py2v_equal1(b)
}

fn (mut self Gauge) init() {
	self.reading = pyrt.none_
	self.count = 0
}

fn (mut self Gauge) read_int() {
	self.reading = 3
	self.count += 1
}

fn (mut self Gauge) read_float() {
	self.reading = 2.5
	self.count += 1
}

fn (mut self Gauge) reset() {
	self.reading = pyrt.none_
}

pub fn py2v_new_gauge() Gauge {
	mut py2v_instance := Gauge{}
	py2v_instance.init()
	return py2v_instance
}

fn main() {
	mut gauge := py2v_new_gauge()
	println((pyrt.str(gauge.reading)).str() + ' ' + (if pyrt.is_none(gauge.reading) {
		'True'
	} else {
		'False'
	}).str())
	gauge.read_int()
	println((pyrt.str(gauge.reading)).str() + ' ' + (if pyrt.eq(gauge.reading, pyrt.box(3)) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (gauge.count).str())
	gauge.read_float()
	println((pyrt.str(gauge.reading)).str() + ' ' + (if pyrt.is_none(gauge.reading) {
		'True'
	} else {
		'False'
	}).str() + ' ' + (gauge.count).str())
	gauge.reset()
	println((pyrt.str(gauge.reading)).str() + ' ' + (if pyrt.is_none(gauge.reading) {
		'True'
	} else {
		'False'
	}).str())
}
