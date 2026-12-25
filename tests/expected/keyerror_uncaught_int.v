module main

import pyrt

pub struct Table {
pub mut:
	m map[int]int
}

fn (mut self Table) init() {
	self.m = map[int]int{
		1: 2
	}
}

pub fn py2v_new_table() Table {
	mut py2v_instance := Table{}
	py2v_instance.init()
	return py2v_instance
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn py2v_map_get1[K, V](m map[K]V, key K) V {
	if value := m[key] { return value }
	pyrt.fail(pyrt.key_error(pyrt.box(key)))
}

fn main() {
	mut table := py2v_new_table()
	table.m[py2v_map_key1(table.m, 5)] += 1
	println(py2v_map_get1[int, int](table.m, 1))
}
