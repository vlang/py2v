module main

import pyrt

pub struct Cache {
pub mut:
	capacity int
	data     map[string]int
	order    []string
}

fn (mut self Cache) init(capacity int) {
	self.capacity = capacity
	self.data = map[string]int{}
	self.order = []string{}
}

fn (mut self Cache) put(key string, value int) {
	if (key in self.data) {
		self.order.delete(self.order.index(key))
	} else if self.order.len >= self.capacity {
		oldest := py2v_list_pop1[string](mut self.order, 0)
		self.data.delete(py2v_map_key1(self.data, oldest))
	}
	self.data[key] = value
	self.order << key
}

fn (mut self Cache) forget(key string) {
	self.data.delete(py2v_map_key1(self.data, key))
}

pub fn py2v_new_cache(capacity int) Cache {
	mut py2v_instance := Cache{}
	py2v_instance.init(capacity)
	return py2v_instance
}

fn py2v_list_pop1[T](mut items []T, index int) T {
	position := if index < 0 { items.len + index } else { index }
	if position < 0 || position >= items.len {
		message := if items.len == 0 { 'pop from empty list' } else { 'pop index out of range' }
		flush_stdout()
		eprintln('IndexError: ' + message)
		exit(1)
	}
	value := items[position]
	items.delete(position)
	return value
}

fn py2v_map_key1[K, V](m map[K]V, key K) K {
	if key !in m { pyrt.fail(pyrt.key_error(pyrt.box(key))) }
	return key
}

fn main() {
	mut cache := py2v_new_cache(2)
	cache.put('a', 1)
	cache.put('b', 2)
	cache.put('c', 3)
	println('${cache.data} ${cache.order}')
	cache.forget('b')
	println((cache.data).str() + ' ' + (if ('b' in cache.data) { 'True' } else { 'False' }).str() + ' ' + (cache.data.len).str())
}
