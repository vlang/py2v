module main

import pyrt

type Any = pyrt.Value

pub struct First {
pub mut:
	name           string
	next           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a First) py2v_equal1(b First) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a First) == (b First) bool {
	return a.py2v_equal1(b)
}

fn (mut self First) init() {
	self.name = 'first'
	self.next = none
}

pub struct Second {
pub mut:
	name           string
	next           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Second) py2v_equal1(b Second) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Second) == (b Second) bool {
	return a.py2v_equal1(b)
}

fn (mut self Second) init() {
	self.name = 'second'
	self.next = none
}

pub struct Holder {
pub mut:
	item           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Holder) py2v_equal1(b Holder) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Holder) == (b Holder) bool {
	return a.py2v_equal1(b)
}

fn (mut self Holder) init() {
	self.item = none
}

fn (mut self Holder) use_first() {
	self.item = py2v_unsupported_init_first_unknown_field_type_next_1()
}

fn (mut self Holder) use_second() {
	self.item = py2v_unsupported_init_second_unknown_field_type_next_2()
}

pub struct Counter {
pub mut:
	next           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Counter) py2v_equal1(b Counter) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Counter) == (b Counter) bool {
	return a.py2v_equal1(b)
}

fn (mut self Counter) init() {
	self.next = none
}

fn (mut self Counter) bump() {
	self.next = 1
}

fn main() {
	mut holder := py2v_unsupported_init_holder_unknown_field_type_item_3()
	holder.use_first()
	println(holder.item.name)
	holder.use_second()
	println(holder.item.name)
	mut first := py2v_unsupported_init_first_unknown_field_type_next_4()
	first.next = py2v_unsupported_init_first_unknown_field_type_next_5()
	mut counter := py2v_unsupported_init_counter_unknown_field_type_next_6()
	counter.bump()
	println('${first.next.name} ${pyrt.str(counter.next)}')
}
