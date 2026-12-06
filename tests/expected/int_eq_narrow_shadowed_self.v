module main

import pyrt

type Any = pyrt.Value

pub struct Other {
pub mut:
	data []int
}

fn (mut self Other) init(data []int) {
	self.data = data
}

pub fn py2v_new_other(data []int) Other {
	mut py2v_instance := Other{}
	py2v_instance.init(data)
	return py2v_instance
}

pub struct Own {
pub mut:
	data           Any
	py2v_identity1 []u8 = [u8(0)]
}

pub fn (a Own) py2v_equal1(b Own) bool {
	return a.py2v_identity1.data == b.py2v_identity1.data
}

pub fn (a Own) == (b Own) bool {
	return a.py2v_equal1(b)
}

fn (mut self Own) init(value Any) {
	self.data = value
}

fn (self Own) check() {
	rows := [py2v_new_other([1, 2])]
	matches := rows.map(it.data == [1, 2])
	println(if matches[0] { 'match' } else { 'miss' })
}

pub fn py2v_new_own(value Any) Own {
	mut py2v_instance := Own{}
	py2v_instance.init(value)
	return py2v_instance
}

fn main() {
	py2v_new_own(3).check()
}
